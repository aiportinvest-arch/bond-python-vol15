"""Ch. 37: measure actual tracking error from daily ETF prices."""
import json, math, os, sys, statistics as st
from itertools import product
from pathlib import Path
R = os.environ.get("AIPORT_ROOT")
if not R:
    print("AIPORT_ROOT is not set. Read ch37/out/ instead.")
    sys.exit(2)
E = json.loads((Path(R) / "site/data/fi_etf_stats.json")
               .read_text(encoding="utf-8"))["data"]
B = ["SHY", "IEF", "TLT", "LQD", "MBB"]
px = {s: dict(E[s]) for s in ["AGG", "BND", *B]}
days = sorted(set.intersection(*map(set, px.values())))
r = {s: [p[b] / p[a] - 1 for a, b in zip(days, days[1:])]
     for s, p in px.items()}
n = len(days) - 1; h = n // 2
# Return differences versus AGG
D = {s: [x - y for x, y in zip(v, r["AGG"])]
     for s, v in r.items()}

def te(w, a, b):
    d = [sum(x * D[s][i] for s, x in w.items())
         for i in range(a, b)]
    return st.stdev(d) * math.sqrt(252) * 100

# Using the first-half covariance, find the weights with the
# smallest variance on a 5% grid
C = [[st.covariance(D[a][:h], D[b][:h]) for b in B]
     for a in B]
def var(w):
    return sum(C[i][j] * w[i] * w[j]
               for i in range(5) for j in range(5))
best = min(((*a, 20 - sum(a)) for a in product(range(21),
            repeat=4) if sum(a) <= 20), key=var)
opt = {s: x / 20 for s, x in zip(B, best)}
print(f"{n} daily returns, {days[0]}~{days[-1]}")
print("Chosen weights:",
      " ".join(f"{s} {x:.0%}" for s, x in opt.items()))
print(f"Annual tracking error (%):"
      f" first {h} days / last {n - h} days / all")
for k, w in (("BND only", {"BND": 1}),
             ("IEF only", {"IEF": 1}),
             ("Five equal weights", {s: 0.2 for s in B}),
             ("Chosen weights", opt)):
    print(f"  {k}: {te(w, 0, h):.2f} / {te(w, h, n):.2f}"
          f" / {te(w, 0, n):.2f}")
