"""Run the frozen M1-M13 rules over an arbitrary period and report per-model
stats with a bootstrap CI on mean R. Usage: run_period.py csv start end out.pkl"""
import sys, collections, pickle
import numpy as np
sys.path.insert(0, "/home/user/OFTC")
from smc_forward.core import load, simulate, COST
from smc_forward.models import Engine, MODEL_NAMES, MAX_HOLD

csv, d0, d1, out = sys.argv[1:5]
df = load(csv)
start = df.index[df.time >= d0][0]
end = df.index[df.time < d1][-1]
orders = sorted(Engine(df).run(start, end), key=lambda o: o.created)
last = len(df) - 1
kept, busy = [], collections.defaultdict(lambda: -1)
for o in orders:
    if o.created <= busy[o.model]:
        continue
    tr, _ = simulate(df, [o], last)
    if tr:
        t = tr[0]
        if t.exit_idx - t.fill_idx > MAX_HOLD:
            k = t.fill_idx + MAX_HOLD; px = df.close.values[k]
            pnl = (px - t.fill_price) if o.side == "long" else (t.fill_price - px)
            t.exit_idx, t.exit_price, t.result = k, px, "TIME"
            t.r = (pnl - COST) / abs(t.fill_price - o.sl)
        busy[o.model] = t.exit_idx; kept.append(("T", o, t))
    else:
        busy[o.model] = min(o.expire, last); kept.append(("U", o, None))
pickle.dump((df, kept), open(out, "wb"))
rng = np.random.default_rng(7)
def boot(r):
    if len(r) < 2: return (np.nan, np.nan)
    m = rng.choice(r, (5000, len(r))).mean(1); return np.percentile(m, [2.5, 97.5])
print(f"period {d0} .. {d1}   bars {end-start+1}")
print(f"{'model':<40}{'n':>4}{'win%':>7}{'sumR':>8}{'avgR':>7}{'PF':>6}  95% CI avgR")
allr = []
rows = []
for m in sorted(MODEL_NAMES):
    r = np.array([t.r for k, o, t in kept if t and o.model == m]); allr += list(r)
    if not len(r): print(f"M{m:<3}{MODEL_NAMES[m]:<36}{0:>4}"); continue
    gp, gl = r[r > 0].sum(), -r[r < 0].sum()
    lo, hi = boot(r)
    rows.append((m, len(r), r.mean()))
    print(f"M{m:<3}{MODEL_NAMES[m]:<36}{len(r):>4}{100*(r>0).mean():>6.0f}%{r.sum():>8.1f}{r.mean():>7.2f}{(gp/gl if gl else 99):>6.2f}  [{lo:+.2f}, {hi:+.2f}]")
a = np.array(allr); lo, hi = boot(a)
print(f"{'ALL':<40}{len(a):>4}{100*(a>0).mean():>6.0f}%{a.sum():>8.1f}{a.mean():>7.2f}{a[a>0].sum()/-a[a<0].sum():>6.2f}  [{lo:+.2f}, {hi:+.2f}]")
