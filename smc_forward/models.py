"""
SMC / ICT entry models M1..M13 as frozen, causal rules.

All parameters below were fixed BEFORE running the September 2025 test and were
not tuned afterwards. At bar i every model reads only bars <= i.
"""
from __future__ import annotations
import numpy as np
import pandas as pd
from .core import Order
from .detect import Structure

# ---- frozen parameters --------------------------------------------------
SWING_LEN = 3          # H1 fractal: 3 bars each side -> known 3h later
H4_SWING_LEN = 2
BUF_ATR = 0.15         # SL buffer beyond structure, x ATR(14)
DISP_ATR = 1.0         # displacement body >= 1.0 ATR ...
DISP_BODY = 0.6        # ... and body/range >= 0.6
EXPIRY = 12            # limit orders live 12 H1 bars
MSS_WINDOW = 12        # MSS must come <= 12 bars after the sweep
MIN_R, MAX_R, FALLBACK_R = 1.5, 4.0, 2.0
MAX_HOLD = 48          # time stop (bars)

MODEL_NAMES = {
    1: "ICT 2022 Model (Sweep → MSS → FVG)",
    2: "BOS + Order Block",
    3: "FVG Continuation",
    4: "OTE 70.5% (Fibonacci)",
    5: "Breaker Block",
    6: "Mitigation Block",
    7: "Inversion FVG (iFVG)",
    8: "Unicorn (Breaker + FVG)",
    9: "Turtle Soup (PDH/PDL)",
    10: "Power of 3 / Judas Swing",
    11: "Silver Bullet (H1 proxy)",
    12: "Order Block + FVG",
    13: "Asian Range Sweep (London)",
}
REVERSAL = {1, 5, 6, 7, 8, 9, 10, 11, 13}


def build_h4_trend(df: pd.DataFrame) -> np.ndarray:
    """H4 trend known at each H1 bar, using only H4 candles already closed."""
    t = df["time"]
    bucket = t.dt.floor("4h")
    g = df.groupby(bucket, sort=True)
    h4 = pd.DataFrame({"time": g["time"].first(), "open": g["open"].first(), "high": g["high"].max(),
                       "low": g["low"].min(), "close": g["close"].last()}).reset_index(drop=True)
    h4_end = (bucket + pd.Timedelta(hours=4)).values
    st = Structure(h4, swing_len=H4_SWING_LEN)
    bucket_vals = bucket.values
    keys = list(pd.unique(bucket_vals))
    pos = {k: n for n, k in enumerate(keys)}
    trend = np.zeros(len(df), dtype=int)
    done = -1
    for i in range(len(df)):
        b = pos[bucket_vals[i]]
        # H4 bucket b complete at close of i if this is its final hour,
        # otherwise previous buckets are complete once a new one starts.
        last_complete = b if (t.iloc[i] + pd.Timedelta(hours=1)) >= pd.Timestamp(h4_end[i]) else b - 1
        while done < last_complete:
            done += 1
            st.step(done)
        trend[i] = st.trend
    return trend


class Engine:
    def __init__(self, df: pd.DataFrame):
        self.df = df
        self.O, self.H, self.L, self.C = (df[c].values for c in ("open", "high", "low", "close"))
        self.T = df["time"]
        self.ny = df["ny"]
        self.st = Structure(df, swing_len=SWING_LEN)
        self.htf = build_h4_trend(df)
        self.orders: list[Order] = []
        self.sweeps: list[dict] = []         # recent liquidity sweeps
        self.day_cache: dict = {}
        self.fired: set = set()               # de-dup keys

    # ---------------------------------------------------------------- utils
    def buf(self, i):
        return BUF_ATR * self.st.atr[i]

    def disp(self, k):
        rng = self.H[k] - self.L[k]
        body = abs(self.C[k] - self.O[k])
        return rng > 0 and body >= DISP_ATR * self.st.atr[k] and body / rng >= DISP_BODY

    def htf_ok(self, i, side, model):
        h = self.htf[i]
        want = 1 if side == "long" else -1
        if model in REVERSAL:
            return h != -want          # not against H4 trend
        return h == want               # continuation needs H4 agreement

    def ny_day(self, i):
        return self.ny.iloc[i].normalize()

    def day_levels(self, i):
        """Previous NY-day high/low, Asian range (20:00-00:00 NY of the
        evening before), midnight open — all from closed bars only."""
        d = self.ny_day(i)
        if d in self.day_cache:
            return self.day_cache[d]
        ny = self.ny
        idx = np.arange(i + 1)
        days = ny.iloc[: i + 1].dt.normalize().values
        prev_days = np.unique(days[days < np.datetime64(d)])
        pdh = pdl = None
        if len(prev_days):
            m = days == prev_days[-1]
            pdh, pdl = self.H[: i + 1][m].max(), self.L[: i + 1][m].min()
        a0 = d - pd.Timedelta(hours=4)          # 20:00 NY previous evening
        am = ((ny.iloc[: i + 1] >= a0) & (ny.iloc[: i + 1] < d)).values
        ah = self.H[: i + 1][am].max() if am.any() else None
        al = self.L[: i + 1][am].min() if am.any() else None
        mo_idx = idx[(ny.iloc[: i + 1] == d).values]
        mo = self.O[mo_idx[0]] if len(mo_idx) else None
        res = dict(pdh=pdh, pdl=pdl, ah=ah, al=al, mo=mo)
        # cache only when the Asian range and midnight open are final
        if mo is not None:
            self.day_cache[d] = res
        return res

    def target(self, i, side, entry, sl):
        """Nearest opposing liquidity giving MIN_R..MAX_R, else FALLBACK_R."""
        risk = abs(entry - sl)
        lv = self.day_levels(i)
        pools = []
        for s in self.st.known_swings(i):
            later = slice(s.idx + 1, i + 1)
            if s.kind == "H" and side == "long" and self.H[later].max(initial=-1e9) < s.price:
                pools.append(s.price)
            if s.kind == "L" and side == "short" and self.L[later].min(initial=1e9) > s.price:
                pools.append(s.price)
        if side == "long":
            pools += [p for p in (lv["pdh"], lv["ah"]) if p]
            cands = sorted(p for p in pools if p > entry)
            for p in cands:
                r = (p - entry) / risk
                if MIN_R <= r <= MAX_R:
                    return p, "liquidity"
            return entry + FALLBACK_R * risk, "2R"
        pools += [p for p in (lv["pdl"], lv["al"]) if p]
        cands = sorted((p for p in pools if p < entry), reverse=True)
        for p in cands:
            r = (entry - p) / risk
            if MIN_R <= r <= MAX_R:
                return p, "liquidity"
        return entry - FALLBACK_R * risk, "2R"

    def add(self, i, model, side, entry, sl, note, ctx, market=False, key=None):
        if key is not None:
            if key in self.fired:
                return
            self.fired.add(key)
        if not self.htf_ok(i, side, model):
            return
        if (side == "long" and sl >= entry) or (side == "short" and sl <= entry):
            return
        tp, tpk = self.target(i, side, entry, sl)
        ctx = dict(ctx, tp_kind=tpk, htf=int(self.htf[i]))
        self.orders.append(Order(model, side, float(entry), float(sl), float(tp), i,
                                 i + (1 if market else EXPIRY), market, note, ctx))

    # ---------------------------------------------------------------- loop
    def run(self, start_i: int, end_i: int):
        for i in range(len(self.df)):
            if i > end_i:
                break
            self.st.step(i)
            self._track_sweeps(i)
            if i < start_i:
                continue
            for ev in self.st.new_events:
                self._on_structure(i, ev)
            self._fvg_models(i)
            self._block_models(i)
            self._session_models(i)
        return self.orders

    # ------------------------------------------------------ liquidity sweeps
    def _track_sweeps(self, i):
        H, L, C = self.H, self.L, self.C
        for s in self.st.known_swings(i):
            if s.swept or s.known_at >= i:
                continue
            if s.kind == "L" and L[i] < s.price:
                s.swept = True
                if C[i] > s.price:          # wick through, close back = sweep
                    self.sweeps.append(dict(side="ssl", swing=s, idx=i, ext=L[i]))
            if s.kind == "H" and H[i] > s.price:
                s.swept = True
                if C[i] < s.price:
                    self.sweeps.append(dict(side="bsl", swing=s, idx=i, ext=H[i]))

    # ------------------------------------------------------ BOS/CHoCH based
    def _on_structure(self, i, ev):
        st, H, L = self.st, self.H, self.L
        bull = ev["side"] == "bull"
        side = "long" if bull else "short"
        ob = ev["ob"]
        b = self.buf(i)

        # M1: ICT 2022 — sweep of opposite liquidity, then MSS within window,
        # with an FVG inside the displacement leg -> limit at FVG CE.
        sw_side = "ssl" if bull else "bsl"
        # sweep happened after the broken swing formed, and <= MSS_WINDOW bars ago
        recent = [s for s in self.sweeps if s["side"] == sw_side and 0 <= i - s["idx"] <= MSS_WINDOW
                  and s["idx"] > ev["swing"].idx]
        if recent:
            sw = recent[-1]
            fv = [f for f in st.fvgs if f.side == ev["side"] and sw["idx"] <= f.idx <= i and not f.inverted]
            if fv:
                f = fv[-1]
                ce = (f.top + f.bot) / 2
                ext = min(L[sw["idx"]:i + 1]) if bull else max(H[sw["idx"]:i + 1])
                sl = ext - b if bull else ext + b
                self.add(i, 1, side, ce, sl, f"Sweep {'SSL' if bull else 'BSL'} → {ev['kind']} → FVG CE",
                         dict(zone=(f.top, f.bot, f.idx), sweep=(sw["idx"], sw["ext"], sw["swing"].price),
                              brk=(ev["swing"].idx, i, ev["level"], ev["kind"])), key=("M1", sw["idx"]))

        # continuation models need a BOS (trend-following break)
        if ev["kind"] == "BOS":
            # M2 / M12: order block retest (M12 when OB left an FVG)
            m = 12 if ob.has_fvg else 2
            entry = ob.top if bull else ob.bot
            sl = ob.bot - b if bull else ob.top + b
            if (bull and self.C[i] > ob.top) or (not bull and self.C[i] < ob.bot):
                self.add(i, m, side, entry, sl, f"BOS → OB retest{' (+FVG)' if m == 12 else ''}",
                         dict(zone=(ob.top, ob.bot, ob.idx), brk=(ev["swing"].idx, i, ev["level"], "BOS")))
            # M4: OTE 70.5% of the impulse leg (leg low = OB leg extreme)
            if bull:
                lo_i = ev["swing"].idx + int(np.argmin(L[ev["swing"].idx:i + 1]))
                lo, hi = L[lo_i], max(H[lo_i:i + 1])
                entry = hi - 0.705 * (hi - lo)
                sl = lo - b
            else:
                hi_i = ev["swing"].idx + int(np.argmax(H[ev["swing"].idx:i + 1]))
                hi, lo = H[hi_i], min(L[hi_i:i + 1])
                entry = lo + 0.705 * (hi - lo)
                sl = hi + b
            if hi - lo >= 2 * st.atr[i]:
                self.add(i, 4, side, entry, sl, "BOS → OTE 0.705",
                         dict(fib=(lo, hi, lo_i if bull else hi_i), brk=(ev["swing"].idx, i, ev["level"], "BOS")))

    # ------------------------------------------------------ FVG based
    def _fvg_models(self, i):
        st, H, L, C = self.st, self.H, self.L, self.C
        b = self.buf(i)
        for f in st.fvgs:
            bull = f.side == "bull"
            # M3: fresh displacement FVG in direction of H1 + H4 trend
            if f.known_at == i and self.disp(f.idx):
                if (bull and st.trend == 1) or (not bull and st.trend == -1):
                    c1 = f.idx - 1
                    sl = L[c1] - b if bull else H[c1] + b
                    self.add(i, 3, "long" if bull else "short", (f.top + f.bot) / 2, sl,
                             "Displacement FVG → CE retrace", dict(zone=(f.top, f.bot, f.idx)), key=("M3", f.idx))
                # M11: Silver Bullet proxy — displacement candle is the
                # 03-04 / 10-11 / 14-15 NY hour
                h = self.ny.iloc[f.idx].hour
                if h in (3, 10, 14):
                    c1 = f.idx - 1
                    sl = L[c1] - b if bull else H[c1] + b
                    self.add(i, 11, "long" if bull else "short", (f.top + f.bot) / 2, sl,
                             f"Silver Bullet {h:02d}:00 NY FVG", dict(zone=(f.top, f.bot, f.idx)), key=("M11", f.idx))
            # M7: inversion FVG after a sweep in the FVG's leg
            if f.inverted and f.inv_at == i and self.disp(i):
                # bear FVG closed above -> bullish iFVG (support)
                side = "long" if f.side == "bear" else "short"
                lo = min(L[f.idx:i + 1]); hi = max(H[f.idx:i + 1])
                swept = any(s["idx"] >= f.idx - 3 and s["idx"] <= i and
                            s["side"] == ("ssl" if side == "long" else "bsl") for s in self.sweeps)
                if swept:
                    entry = f.top if side == "long" else f.bot
                    sl = lo - b if side == "long" else hi + b
                    self.add(i, 7, side, entry, sl, "Sweep → FVG inverted → retest",
                             dict(zone=(f.top, f.bot, f.idx)), key=("M7", f.idx))

    # ------------------------------------------------------ breaker / mitigation
    def _block_models(self, i):
        st, H, L = self.st, self.H, self.L
        b = self.buf(i)
        for ob in st.obs:
            if ob.broken_at != i:
                continue
            # a broken bearish OB flips to bullish support (and vice versa)
            side = "long" if ob.side == "bear" else "short"
            seg = slice(ob.idx, i + 1)
            if side == "long":
                prior = [s for s in st.known_swings(ob.known_at, "L") if s.idx < ob.idx]
                swept = bool(prior) and L[seg].min() < prior[-1].price
                entry, sl = ob.top, ob.bot - b
                ext_i = ob.idx + int(np.argmin(L[seg]))
            else:
                prior = [s for s in st.known_swings(ob.known_at, "H") if s.idx < ob.idx]
                swept = bool(prior) and H[seg].max() > prior[-1].price
                entry, sl = ob.bot, ob.top + b
                ext_i = ob.idx + int(np.argmax(H[seg]))
            if swept:
                # M8 Unicorn when an FVG of the breaking leg overlaps the breaker
                fside = "bull" if side == "long" else "bear"
                ov = [f for f in st.fvgs if f.side == fside and ext_i <= f.idx <= i
                      and f.bot < ob.top and f.top > ob.bot]
                if ov:
                    f = ov[-1]
                    top, bot = min(f.top, ob.top), max(f.bot, ob.bot)
                    e = top if side == "long" else bot
                    self.add(i, 8, side, e, sl, "Breaker ∩ FVG",
                             dict(zone=(ob.top, ob.bot, ob.idx), zone2=(f.top, f.bot, f.idx)), key=("M8", ob.idx))
                else:
                    self.add(i, 5, side, entry, sl, "Sweep → break back → breaker retest",
                             dict(zone=(ob.top, ob.bot, ob.idx)), key=("M5", ob.idx))
            else:
                self.add(i, 6, side, entry, sl, "Failed swing → mitigation block retest",
                         dict(zone=(ob.top, ob.bot, ob.idx)), key=("M6", ob.idx))

    # ------------------------------------------------------ session / level models
    def _session_models(self, i):
        H, L, C, O = self.H, self.L, self.C, self.O
        nyh = self.ny.iloc[i].hour
        d = self.ny_day(i)
        lv = self.day_levels(i)
        b = self.buf(i)
        # M9 Turtle Soup at previous-day high/low: wick through, close back
        if lv["pdh"] and H[i] > lv["pdh"] and C[i] < lv["pdh"]:
            self.add(i, 9, "short", C[i], H[i] + b, "False break PDH → fade",
                     dict(level=lv["pdh"]), market=True, key=("M9", d, "H"))
        if lv["pdl"] and L[i] < lv["pdl"] and C[i] > lv["pdl"]:
            self.add(i, 9, "long", C[i], L[i] - b, "False break PDL → fade",
                     dict(level=lv["pdl"]), market=True, key=("M9", d, "L"))
        if lv["ah"] is None or lv["mo"] is None:
            return
        day_mask = (self.ny.iloc[: i + 1].dt.normalize() == d).values
        dlo, dhi = L[: i + 1][day_mask].min(), H[: i + 1][day_mask].max()
        # M13: London killzone (02-05 NY) raid of the Asian range + rejection
        if 2 <= nyh <= 4:
            if L[i] < lv["al"] and C[i] > lv["al"]:
                self.add(i, 13, "long", C[i], L[i] - b, "London sweeps Asian low",
                         dict(level=lv["al"], level2=lv["ah"]), market=True, key=("M13", d))
            if H[i] > lv["ah"] and C[i] < lv["ah"]:
                self.add(i, 13, "short", C[i], H[i] + b, "London sweeps Asian high",
                         dict(level=lv["ah"], level2=lv["al"]), market=True, key=("M13", d))
        # M10: Power of 3 — Judas below/above midnight open that took the
        # Asian extreme, then a displacement close back across the open
        if 2 <= nyh <= 9 and self.disp(i):
            if dlo < lv["al"] and dlo < lv["mo"] and C[i] > lv["mo"] and C[i] > O[i]:
                e = C[i] - 0.5 * (C[i] - dlo)
                self.add(i, 10, "long", e, dlo - b, "Judas below midnight open → distribution up",
                         dict(level=lv["mo"]), key=("M10", d))
            if dhi > lv["ah"] and dhi > lv["mo"] and C[i] < lv["mo"] and C[i] < O[i]:
                e = C[i] + 0.5 * (dhi - C[i])
                self.add(i, 10, "short", e, dhi + b, "Judas above midnight open → distribution down",
                         dict(level=lv["mo"]), key=("M10", d))
