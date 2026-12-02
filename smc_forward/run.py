import sys, json, collections
import pandas as pd
sys.path.insert(0, "/home/user/OFTC")
from smc_forward.core import load, simulate
from smc_forward.models import Engine, MODEL_NAMES, MAX_HOLD

df = load(sys.argv[1])
start = df.index[df.time >= "2025-09-01"][0]
end = df.index[df.time < "2025-10-01"][-1]
eng = Engine(df)
orders = eng.run(start, end)
# one position (pending or open) per model at a time: decided causally
orders.sort(key=lambda o: o.created)
last = len(df) - 1
kept, busy_until = [], collections.defaultdict(lambda: -1)
for o in orders:
    if o.created <= busy_until[o.model]:
        continue
    tr, un = simulate(df, [o], last)
    if tr:
        t = tr[0]
        # time stop
        if t.exit_idx - t.fill_idx > MAX_HOLD:
            k = t.fill_idx + MAX_HOLD
            px = df.close.values[k]
            t.exit_idx, t.exit_price, t.result = k, px, "TIME"
            risk = abs(t.fill_price - o.sl)
            pnl = (px - t.fill_price) if o.side == "long" else (t.fill_price - px)
            t.r = (pnl - 0.30) / risk
        busy_until[o.model] = t.exit_idx
        kept.append(("T", o, t))
    else:
        busy_until[o.model] = min(o.expire, last)
        kept.append(("U", o, None))
print("orders", len(orders), "kept", len(kept))
stat = collections.defaultdict(list)
for k, o, t in kept:
    if t: stat[o.model].append(t)
tot = []
for m in sorted(MODEL_NAMES):
    ts = stat[m]; rs = [t.r for t in ts]; tot += rs
    w = sum(r > 0 for r in rs)
    print(f"M{m:<2} {MODEL_NAMES[m]:<36} n={len(ts):3d} win={w:3d} sumR={sum(rs):7.2f} unfilled={sum(1 for k,o,t in kept if k=='U' and o.model==m)}")
print("TOTAL n", len(tot), "sumR %.2f" % sum(tot), "win", sum(r>0 for r in tot))
import pickle; pickle.dump((df, kept), open(sys.argv[2], "wb"))
