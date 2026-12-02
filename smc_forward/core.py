"""
Core infrastructure for a no-look-ahead SMC forward test.

Golden rule: at bar i the strategy may only read bars[0..i] (closed candles).
Every structure (swing, BOS, OB, FVG) carries the index of the bar at which it
became *knowable* (`known_at`). Orders are created at the close of bar i and can
fill at the earliest on bar i+1.
"""
from __future__ import annotations
from dataclasses import dataclass, field
import pandas as pd

COST = 0.30          # round-trip spread+slippage in USD per oz (XAUUSD retail)


def load(path: str) -> pd.DataFrame:
    # rows carry 7 fields (time, o, h, l, c, minutes, tick volume) under a 6-name header
    df = pd.read_csv(path, sep="\t", header=None, skiprows=1,
                     names=["time", "open", "high", "low", "close", "mins", "vol"])
    df["time"] = pd.to_datetime(df["time"])          # UTC
    df = df[["time", "open", "high", "low", "close"]].reset_index(drop=True)
    df["ny"] = df["time"] - pd.Timedelta(hours=4)     # New York (EDT, valid Jun–Oct)
    return df


@dataclass
class Swing:
    idx: int          # bar where the extreme printed
    price: float
    kind: str         # 'H' or 'L'
    known_at: int     # bar where it is confirmed (idx + right)
    swept: bool = False
    broken: bool = False


@dataclass
class FVG:
    idx: int          # middle candle index
    top: float
    bot: float
    side: str         # 'bull' or 'bear'
    known_at: int     # = idx + 1 (third candle closed)
    filled: bool = False
    inverted: bool = False
    inv_at: int = -1


@dataclass
class OB:
    idx: int
    top: float
    bot: float
    side: str         # 'bull' / 'bear'
    known_at: int     # bar of the BOS/CHoCH that validated it
    mitigated: bool = False
    broken: bool = False
    broken_at: int = -1
    has_fvg: bool = False


@dataclass
class Order:
    model: int
    side: str                 # 'long' / 'short'
    entry: float
    sl: float
    tp: float
    created: int              # bar index where decision was made (closed)
    expire: int               # last bar on which a limit can fill
    market: bool = False      # fill at open of created+1
    note: str = ""
    ctx: dict = field(default_factory=dict)   # drawing context (zones etc.)


@dataclass
class Trade:
    order: Order
    fill_idx: int
    fill_price: float
    exit_idx: int = -1
    exit_price: float = 0.0
    result: str = "open"      # 'TP','SL','EXP','open'
    r: float = 0.0


def simulate(df: pd.DataFrame, orders: list[Order], last_idx: int) -> tuple[list[Trade], list[Order]]:
    """Fill + manage orders bar-by-bar. Conservative: if SL and TP are both
    touched inside the same candle, SL is assumed first. A limit order that
    fills on a bar which also touches SL is counted as a loss."""
    H, L, O = df["high"].values, df["low"].values, df["open"].values
    trades, unfilled = [], []
    for od in orders:
        risk = abs(od.entry - od.sl)
        if risk <= 0:
            continue
        filled = None
        if od.market:
            j = od.created + 1
            if j <= last_idx:
                filled = (j, O[j])
        else:
            for j in range(od.created + 1, min(od.expire, last_idx) + 1):
                # cancel limit if TP reached before fill (setup ran away)
                if od.side == "long":
                    if L[j] <= od.entry:
                        filled = (j, min(od.entry, O[j])); break
                    if H[j] >= od.tp:
                        break
                else:
                    if H[j] >= od.entry:
                        filled = (j, max(od.entry, O[j])); break
                    if L[j] <= od.tp:
                        break
        if filled is None:
            unfilled.append(od)
            continue
        j0, px = filled
        t = Trade(od, j0, px)
        risk = abs(px - od.sl)
        for k in range(j0, last_idx + 1):
            if od.side == "long":
                hit_sl = L[k] <= od.sl
                hit_tp = H[k] >= od.tp
                if hit_sl:
                    t.exit_idx, t.exit_price, t.result = k, min(od.sl, O[k]) if k > j0 else od.sl, "SL"; break
                if hit_tp and (od.market or k > j0):   # limit fill bar: intrabar order unknown -> no TP credit
                    t.exit_idx, t.exit_price, t.result = k, od.tp, "TP"; break
            else:
                hit_sl = H[k] >= od.sl
                hit_tp = L[k] <= od.tp
                if hit_sl:
                    t.exit_idx, t.exit_price, t.result = k, max(od.sl, O[k]) if k > j0 else od.sl, "SL"; break
                if hit_tp and (od.market or k > j0):   # limit fill bar: intrabar order unknown -> no TP credit
                    t.exit_idx, t.exit_price, t.result = k, od.tp, "TP"; break
        if t.result == "open":
            t.exit_idx, t.exit_price = last_idx, df["close"].values[last_idx]
        pnl = (t.exit_price - px) if od.side == "long" else (px - t.exit_price)
        pnl -= COST
        t.r = pnl / risk if risk > 0 else 0.0
        trades.append(t)
    return trades, unfilled
