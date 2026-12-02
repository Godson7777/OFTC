"""Truncation test: orders decided at bar i must be identical whether or not
bars > i exist. Any difference = look-ahead leak."""
import sys
sys.path.insert(0, "/home/user/OFTC")
from smc_forward.core import load
from smc_forward.models import Engine

df = load(sys.argv[1])
start = df.index[df.time >= "2025-09-01"][0]
end = df.index[df.time < "2025-10-01"][-1]
key = lambda o: (o.model, o.side, o.created, round(o.entry, 4), round(o.sl, 4), round(o.tp, 4), o.note)
full = sorted(key(o) for o in Engine(df).run(start, end))
bad = 0
for cut in range(start + 20, end, 37):
    part = sorted(key(o) for o in Engine(df.iloc[:cut + 1].copy()).run(start, cut))
    ref = [k for k in full if k[2] <= cut]
    if part != ref:
        bad += 1
        print("MISMATCH at cut", cut, set(part) ^ set(ref))
print("cuts tested:", len(range(start + 20, end, 37)), "mismatches:", bad, "orders:", len(full))
