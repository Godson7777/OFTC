import sys, json, pickle, math
sys.path.insert(0, "/home/user/OFTC")
from smc_forward.models import MODEL_NAMES, Engine
from smc_forward.core import load

df, kept = pickle.load(open(sys.argv[1], "rb"))
# re-run detector once to export swings/events (purely for display, with known_at)
start = df.index[df.time >= "2025-09-01"][0]
end = df.index[df.time < "2025-10-01"][-1]
eng = Engine(df); eng.run(start, end)
last_exit = max([t.exit_idx for k, o, t in kept if t] + [o.expire for k, o, t in kept])
a, b = start - 30, min(len(df) - 1, last_exit + 8)
bars = [[str(df.time[i])[:16], round(df.open[i], 2), round(df.high[i], 2), round(df.low[i], 2), round(df.close[i], 2)] for i in range(a, b + 1)]
rel = lambda i: int(i - a)
trades = []
for n, (k, o, t) in enumerate(sorted(kept, key=lambda x: x[1].created), 1):
    c = o.ctx
    d = dict(n=n, m=o.model, side=o.side, created=rel(o.created), expire=rel(min(o.expire, b)),
             entry=round(o.entry, 2), sl=round(o.sl, 2), tp=round(o.tp, 2), note=o.note,
             market=o.market, tpk=c.get("tp_kind"), htf=c.get("htf"),
             rr=round(abs(o.tp - o.entry) / abs(o.entry - o.sl), 2))
    for z in ("zone", "zone2"):
        if z in c: d[z] = [round(c[z][0], 2), round(c[z][1], 2), rel(c[z][2])]
    if "sweep" in c: d["sweep"] = [rel(c["sweep"][0]), round(c["sweep"][1], 2), round(c["sweep"][2], 2)]
    if "brk" in c: d["brk"] = [rel(c["brk"][0]), rel(c["brk"][1]), round(c["brk"][2], 2), c["brk"][3]]
    if "fib" in c: d["fib"] = [round(c["fib"][0], 2), round(c["fib"][1], 2), rel(c["fib"][2])]
    if "level" in c: d["level"] = round(c["level"], 2)
    if "level2" in c: d["level2"] = round(c["level2"], 2)
    if t:
        d.update(filled=True, fill=rel(t.fill_idx), fillpx=round(t.fill_price, 2), exit=rel(t.exit_idx),
                 exitpx=round(t.exit_price, 2), res=t.result, r=round(t.r, 2))
    else:
        d.update(filled=False)
    trades.append(d)
sw = [[rel(s.idx), round(s.price, 2), s.kind, rel(s.known_at)] for s in eng.st.swings if a <= s.idx <= b]
ev = [[rel(e["swing"].idx), rel(e["idx"]), round(e["level"], 2), e["kind"], e["side"]] for e in eng.st.events if a <= e["idx"] <= b and e["swing"].idx >= a]
json.dump(dict(bars=bars, trades=trades, swings=sw, events=ev, names=MODEL_NAMES, sep_start=rel(start)), open(sys.argv[2], "w"))
tt = [t for t in trades if t["filled"]]
print(len(bars), "bars", len(trades), "orders", len(tt), "filled", len(sw), "swings", len(ev), "events")
for t in tt: print(t["n"], "M%d" % t["m"], t["side"], bars[t["created"]][0], t["entry"], t["sl"], t["tp"], t["res"], t["r"], t["tpk"])
