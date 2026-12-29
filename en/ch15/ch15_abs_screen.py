# ch15_abs_screen.py — run the A22 and A23 screen files with node,
# rewrite the waterfall, and measure how much each layer swings
# using real ETF prices.
import json, sys
from pathlib import Path

HERE = Path(__file__).resolve().parent
sys.path[:0] = [str(HERE), str(HERE.parent / "ch11")]
from ch11_screen import root, screen

ROOT = root("ch15/out/ch15_abs_screen.txt")
load = lambda f: json.loads((ROOT / "site" / "data" / f)
                            .read_text(encoding="utf-8"))["data"]
kpi = lambda sid, **o: " / ".join(
    x for _, x in screen(ROOT, sid, **o)["kpis"])
print("[1] A22 start values:", kpi("A22"))

def waterfall(loss, tr):             # fi-engine.js:368
    out, rem = [], loss
    for w in reversed(tr):           # fill from the back (equity)
        out.append(min(rem, w))
        rem -= out[-1]
    return out[::-1]

print("[2] Pool loss: equity / mezzanine / senior (loss pp, rate)")
W = [0.80, 0.15, 0.05]
for loss in (0.03, 0.12, 0.17, 0.30):
    a = waterfall(loss, W)
    print(f"    {loss:4.0%}: " + " / ".join(
        f"{x * 100:.1f}({x / w:.1%})"
        for x, w in zip(a[::-1], W[::-1])))
print("[3] A23: equity / mezzanine / senior / PF expected loss")
for name, inp in {
        "start values": {}, "excess spread 5%": dict(xs=5),
        "mezzanine 5%": dict(mz=5), "PF on": dict(pf=True),
        "senior 90%, mezzanine 30%": dict(sr=90, mz=30)}.items():
    print(f"    {name}: " + kpi("A23", **inp))
E = load("fi_etf_stats.json")
print("[4] ETFs, public price data: return / max drawdown / low date")
for k in ("JAAA", "CLOZ", "MBB", "AGG"):
    pk, low = 0.0, (0.0, "")
    for r in E[k]:
        pk = max(pk, r[1])
        low = min(low, (r[1] / pk - 1, r[0]))
    print(f"    {k}: {E[k][-1][1] / E[k][0][1] - 1:+.1%}"
          f" / {low[0]:.2%} / {low[1]}")
print(f"    sample {E['JAAA'][0][0]} to {E['JAAA'][-1][0]},"
      f" {len(E['JAAA'])} trading days")
q = [a[1] / b[1] for a, b in zip(E["MBB"], E["AGG"])]
rel = [y / x - 1 for x, y in zip(q, q[60:])]
print(f"    MBB/AGG 60-trading-day relative return"
      f" {min(rel):+.2%} to {max(rel):+.2%}")
