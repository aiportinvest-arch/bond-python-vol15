# Chapter 4: compare two call functions, then feed in 3y KTB history.
import json, os, subprocess, sys
from pathlib import Path
from ch04_tree_oas import tree, value
if "AIPORT_ROOT" not in os.environ:
    print("AIPORT_ROOT is not set. Read the output in out/.")
    sys.exit(2)
ROOT = Path(os.environ["AIPORT_ROOT"])
JS = r"""
const R = process.argv[1], out = {};
const FI = require(R + "/site/assets/fi-engine.js");
for (const n of [10, 50, 100, 250]) {
  const t = FI.hoLeeTree(0.04, 0.01, 5, n);
  out[n] = [FI.treeBond(t), FI.treeCallableQL(t),
    FI.treeBond(t, 0.05, 100)];
}
out.any = FI.oasOf(FI.hoLeeTree(), 100) * 1e4;
console.log(JSON.stringify(out));
"""
def load(f): return json.loads((ROOT / f).read_bytes())
r = subprocess.run(
    [os.environ.get("NODE", "node"), "-e", JS, str(ROOT)],
    stdout=subprocess.PIPE, encoding="utf-8", check=True)
e = json.loads(r.stdout); b = tree()
ev = dict(call=100, every=True)
mine = value(b), value(b, call=100), value(b, **ev)
print("Engine (50 steps)", *(f"{x:.6f}" for x in e["50"]))
print("Python (50 steps)", *(f"{x:.6f}" for x in mine))
print("\nStep  Straight  1/y call  step call  Diff")
for n in ("10", "50", "100", "250"):
    s, q, a = e[n]
    print(f"{n:>4}{s:>10.3f}{q:>10.3f}{a:>11.3f}", f"{q - a:.3f}")
ac = value(b, accrue=True, **ev)
print(f"Every-step call plus accrued interest: {ac:.3f}")
T = load("test/engine_js_result.json")
q = next(x for x in T["quantlib"] if x["id"] == "Q5")
print("Test Q5: QuantLib", round(q["quantlib"], 6),
      "engine (250 steps)", round(q["ours"], 6))
print(f"OAS at price 100, every-step call rule: {e['any']:.1f}bp")

kts = load("site/data/fi_krx.json")["data"]["kts"]
k3 = [kts[d]["3"] for d in sorted(kts) if kts[d].get("3")]
ch = [(y - x) * 100 for x, y in zip(k3, k3[60:])]
t = tree(.04 + min(ch) / 1e4)
print(f"\nKTB 3y, {len(k3)} trading days,",
      f"60-trading-day change {min(ch):.1f} to {max(ch):+.1f}bp")
s, c = value(t) / mine[0], value(t, call=100) / mine[1]
print(f"At the largest fall: straight {s - 1:+.2%},",
      f"callable {c - 1:+.2%}")
