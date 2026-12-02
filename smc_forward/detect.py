"""
Incremental (bar-by-bar) SMC structure detector. Call `step(i)` for i = 0..N-1
in order; after `step(i)` the state reflects ONLY bars 0..i.
"""
from __future__ import annotations
import numpy as np
from .core import Swing, FVG, OB


class Structure:
    def __init__(self, df, swing_len=3, atr_len=14, fvg_min_atr=0.15):
        self.df = df
        self.O, self.H, self.L, self.C = (df[c].values for c in ("open", "high", "low", "close"))
        self.n = swing_len
        self.fvg_min_atr = fvg_min_atr
        tr = np.maximum(self.H - self.L, np.maximum(abs(self.H - np.roll(self.C, 1)), abs(self.L - np.roll(self.C, 1))))
        tr[0] = self.H[0] - self.L[0]
        # Wilder ATR, causal
        atr = np.zeros_like(tr)
        atr[0] = tr[0]
        for k in range(1, len(tr)):
            atr[k] = atr[k - 1] + (tr[k] - atr[k - 1]) / atr_len
        self.atr = atr
        self.swings: list[Swing] = []
        self.fvgs: list[FVG] = []
        self.obs: list[OB] = []
        self.events: list[dict] = []        # BOS / CHoCH log
        self.trend = 0
        self.last_sh: Swing | None = None
        self.last_sl: Swing | None = None
        self.new_events: list[dict] = []    # events produced on the current bar

    # ------------------------------------------------------------------
    def step(self, i: int):
        H, L, C, O, n = self.H, self.L, self.C, self.O, self.n
        self.new_events = []
        # 1) swing confirmation (fractal, n bars each side) -> known at i
        j = i - n
        if j - n >= 0:
            if H[j] == max(H[j - n:i + 1]) and H[j] > max(H[j - n:j]):
                s = Swing(j, H[j], "H", i)
                self.swings.append(s)
                self.last_sh = s
            if L[j] == min(L[j - n:i + 1]) and L[j] < min(L[j - n:j]):
                s = Swing(j, L[j], "L", i)
                self.swings.append(s)
                self.last_sl = s
        # 2) FVG (3-candle imbalance) known at close of i
        if i >= 2:
            mn = self.fvg_min_atr * self.atr[i]
            if L[i] > H[i - 2] and L[i] - H[i - 2] >= mn:
                self.fvgs.append(FVG(i - 1, L[i], H[i - 2], "bull", i))
            if H[i] < L[i - 2] and L[i - 2] - H[i] >= mn:
                self.fvgs.append(FVG(i - 1, L[i - 2], H[i], "bear", i))
        # 3) FVG fill / inversion bookkeeping (uses bar i only)
        for f in self.fvgs:
            if f.known_at >= i or f.inverted:
                continue
            if f.side == "bull":
                if L[i] <= f.bot:
                    f.filled = True
                if C[i] < f.bot:
                    f.inverted, f.inv_at = True, i
            else:
                if H[i] >= f.top:
                    f.filled = True
                if C[i] > f.top:
                    f.inverted, f.inv_at = True, i
        # 4) OB mitigation / breaking (breaker candidates)
        for ob in self.obs:
            if ob.known_at >= i or ob.broken:
                continue
            if ob.side == "bull":
                if L[i] <= ob.top:
                    ob.mitigated = True
                if C[i] < ob.bot:
                    ob.broken, ob.broken_at = True, i
            else:
                if H[i] >= ob.bot:
                    ob.mitigated = True
                if C[i] > ob.top:
                    ob.broken, ob.broken_at = True, i
        # 5) structure break on CLOSE
        sh, sl = self.last_sh, self.last_sl
        if sh and not sh.broken and C[i] > sh.price:
            sh.broken = True
            kind = "BOS" if self.trend == 1 else "CHoCH"
            self.trend = 1
            ob = self._make_ob(sh.idx, i, "bull")
            ev = dict(kind=kind, side="bull", level=sh.price, swing=sh, idx=i, ob=ob)
            self.events.append(ev); self.new_events.append(ev)
        if sl and not sl.broken and C[i] < sl.price:
            sl.broken = True
            kind = "BOS" if self.trend == -1 else "CHoCH"
            self.trend = -1
            ob = self._make_ob(sl.idx, i, "bear")
            ev = dict(kind=kind, side="bear", level=sl.price, swing=sl, idx=i, ob=ob)
            self.events.append(ev); self.new_events.append(ev)

    # ------------------------------------------------------------------
    def _make_ob(self, swing_idx: int, i: int, side: str):
        """Bullish OB = last down-close candle at/before the lowest low of the
        leg that broke structure (searched in [swing_idx, i])."""
        H, L, O, C = self.H, self.L, self.O, self.C
        lo, hi = swing_idx, i
        if side == "bull":
            m = lo + int(np.argmin(L[lo:hi + 1]))
            k = m
            while k >= max(lo - 5, 0) and not (C[k] < O[k]):
                k -= 1
            if k < max(lo - 5, 0):
                k = m
            top, bot = H[k], min(L[k], L[m])
        else:
            m = lo + int(np.argmax(H[lo:hi + 1]))
            k = m
            while k >= max(lo - 5, 0) and not (C[k] > O[k]):
                k -= 1
            if k < max(lo - 5, 0):
                k = m
            top, bot = max(H[k], H[m]), L[k]
        ob = OB(k, top, bot, side, i)
        # imbalance left by the move away from the OB (FVG between k and i)
        ob.has_fvg = any(f.side == side and k <= f.idx <= i for f in self.fvgs)
        # OB already traded through between k and i? (then it is not fresh)
        self.obs.append(ob)
        return ob

    # helpers -----------------------------------------------------------
    def known_swings(self, i, kind=None):
        return [s for s in self.swings if s.known_at <= i and (kind is None or s.kind == kind)]
