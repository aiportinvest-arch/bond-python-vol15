# ch12_screen.py — runs the A17 screen file with node, checks it
# against the Python formulas, and recounts the actual spread data
# behind the screen's "What history shows" sentence.
import json, sys
from pathlib import Path
from statistics import median

HERE = Path(__file__).resolve().parent
sys.path[:0] = [str(HERE), str(HERE.parent / "ch11")]
from ch11_screen import root, screen

ROOT = root("ch12/out/ch12_screen.txt")
load = lambda f: json.loads((ROOT / "site" / "data" / f)
                            .read_text(encoding="utf-8"))["data"]
base = screen(ROOT, "A17")
print("[1] Panel 04: collateral ratio / recovery / spread"
      " / price / loss")
for row in base["tables"][0]:
    print("   ", " / ".join(row))
print("[2] Changing inputs: recovery / spread / unsecured / price")
for name, inp in {
        "Collateral 80%": dict(oc=80),
        "Collateral 50%, issuer recovery 20%": dict(oc=50, ri=20),
        "Collateral 80%, hazard rate 8%": dict(oc=80, lam=8),
        "Collateral 80%, maturity 10y": dict(oc=80, T=10)}.items():
    k = [x for _, x in screen(ROOT, "A17", **inp)["kpis"]]
    print(f"    {name}: " + " / ".join(k))
s = {k: {r[0]: r[1] for r in v} for k, v
     in load("fi_spread_kr.json")["series"].items()}
days = sorted(set(s["aa"]) & set(s["bbb"]) & set(s["ktb3"]))
print(f"[3] 3y spreads (bp) {days[0]} ~ {days[-1]},"
      f" {len(days)} business days\n    min / median / max / last")
for name, a, b in (("AA- − KTB", "aa", "ktb3"),
                   ("BBB- − KTB", "bbb", "ktb3"),
                   ("BBB- − AA-", "bbb", "aa")):
    g = [(s[a][d] - s[b][d]) * 100 for d in days]
    print(f"    {name}: {min(g):.1f} / {median(g):.1f}"
          f" / {max(g):.1f} / {g[-1]:.1f}")
M = load("fi_market_map.json")
C = M["products"]["covered"]
cp = sorted(r["cpn"] for r in C["rows"])
yr = sorted(r["yrs"] for r in C["rows"])
bal = sum(r["bal"] for r in C["rows"]) / 1e12
print(f"[4] Product map ({M['asof']}): {C['n']} covered bonds,"
      f" balance KRW {bal:.2f} trillion\n"
      f"    coupon {cp[0]:.2f}~{cp[-1]:.2f}%,"
      f" remaining maturity {yr[0]:.1f}~{yr[-1]:.1f}y")
