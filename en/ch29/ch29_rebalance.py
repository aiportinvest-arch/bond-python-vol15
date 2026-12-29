"""Ch. 29: run the bands of the rebalancing screen (D02) on real
ETF prices."""
import json, os, sys
from pathlib import Path

if not os.environ.get("AIPORT_ROOT"):
    print("Without the site source, "
          "read the output files in ch29/out/ instead.")
    sys.exit(2)
DATA = Path(os.environ["AIPORT_ROOT"]) / "site/data"
D = json.loads((DATA / "fi_etf_stats.json").read_text("utf-8"))
PX = [D["data"][s] for s in ("IEF", "LQD", "HYG")]
W0 = [0.5, 0.3, 0.2]

def reb(days, band, bp=10):   # turnover = half the sum of weight changes
    w, v, cost, far, when = W0, 1.0, 0.0, 0.0, []
    for i in range(-days, 0):
        x = [a * p[i][1] / p[i - 1][1]
             for a, p in zip(w, PX)]
        v, w = v * sum(x), [a / sum(x) for a in x]
        gap = [abs(a - b) for a, b in zip(w, W0)]
        far = max(far, *gap)
        if max(gap) > band / 100:
            c = sum(gap) / 2 * bp / 1e4
            v, cost, w = v * (1 - c), cost + c, W0
            when.append(PX[0][i][0])
    return v - 1, cost, far, when

print("Band  Count  Cost(bp)  Return   Max drift(pp)")
for b in (0.5, 1, 2, 99):
    r, c, far, when = reb(500, b)
    print(f"±{b:<4} {len(when):<5}  {c * 1e4:<8.2f}  {r:+.3%}  "
          f"{far * 100:.2f}")
print("±1 rebalancing dates", *reb(500, 1)[3])
for days in (250, 750):
    a, z = reb(days, 1), reb(days, 99)
    print(f"{days} days: ±1 {a[0]:+.2%} (rebalances: {len(a[3])}),"
          f" hold {z[0]:+.2%}")
