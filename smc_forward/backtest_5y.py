"""5-year run of the frozen rules: yearly chunks (3-month warm-up each) in
parallel, then pooled stats. Usage: backtest_5y.py csv out.pkl"""
import sys, collections, pickle
from multiprocessing import Pool
import numpy as np, pandas as pd
sys.path.insert(0, "/home/user/OFTC")
from smc_forward.core import load, simulate, COST
from smc_forward.models import Engine, MAX_HOLD

CSV = sys.argv[1]
YEARS = [("2021-08-01", "2022-08-01"), ("2022-08-01", "2023-08-01"), ("2023-08-01", "2024-08-01"),
         ("2024-08-01", "2025-08-01"), ("2025-08-01", "2026-08-01")]

def chunk(p):
    d0, d1 = p
    full = load(CSV)
    w0 = pd.Timestamp(d0) - pd.DateOffset(months=3)
    w1 = pd.Timestamp(d1) + pd.DateOffset(months=1)
    df = full[(full.time >= w0) & (full.time < w1)].reset_index(drop=True)
    start = df.index[df.time >= d0][0]; end = df.index[df.time < d1][-1]
    orders = sorted(Engine(df).run(start, end), key=lambda o: o.created)
    last = len(df) - 1; out = []; busy = collections.defaultdict(lambda: -1)
    for o in orders:
        if o.created <= busy[o.model]: continue
        tr, _ = simulate(df, [o], last)
        if not tr:
            busy[o.model] = min(o.expire, last); continue
        t = tr[0]
        if t.exit_idx - t.fill_idx > MAX_HOLD:
            k = t.fill_idx + MAX_HOLD; px = df.close.values[k]
            pnl = (px - t.fill_price) if o.side == "long" else (t.fill_price - px)
            t.exit_idx, t.exit_price, t.result = k, px, "TIME"; t.r = (pnl - COST) / abs(t.fill_price - o.sl)
        busy[o.model] = t.exit_idx
        out.append(dict(model=o.model, side=o.side, created=df.time[o.created], fill=df.time[t.fill_idx],
                        exit=df.time[t.exit_idx], r=t.r, res=t.result))
    return out

if __name__ == "__main__":
    with Pool(5) as pool:
        res = pool.map(chunk, YEARS)
    tr = pd.DataFrame([x for r in res for x in r])
    tr.to_pickle(sys.argv[2]); print("trades", len(tr))
