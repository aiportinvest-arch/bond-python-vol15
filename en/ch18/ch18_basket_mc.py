# ch18_basket_mc.py - reruns the 5,000 simulations of A28 with the real
# engine's random numbers, checks them against the integrated
# probabilities, and reads ETF price returns for the TRS case (A26).
import os, sys, json, subprocess
from pathlib import Path

if "AIPORT_ROOT" not in os.environ:
    print("Without the site source, read the output files in ch18/out/.")
    sys.exit(2)
ROOT = Path(os.environ["AIPORT_ROOT"]).resolve()
JS = """
const FI = require(process.argv[1]), lam = .02, rho = .3, NS = 5000;
const s1 = FI.cdsS(lam, .4, .05) * 100;
const f1 = FI.nthToDefault(1, 5, lam, rho, .4, .05).s * 100;
const g = FI.rng(11).g, out = [];
for (let s = 0; s < NS; s++) {
  const Z = g(), t = [];
  for (let i = 0; i < 5; i++) {
    const u = FI.N(Math.sqrt(rho) * Z + Math.sqrt(1 - rho) * g());
    t.push(-Math.log(1 - Math.min(u, 1 - 1e-12)) / lam);
  }
  const k = t.filter(x => x <= 5).length, first = Math.min(5, ...t);
  out.push([k, -60 * k, -60 * k + (k ? 60 : 0) - f1 * first,
    -t.reduce((a, x) => a + s1 * Math.min(x, 5), 0)]);
}
const ex = [0, 0, 0, 0, 0, 0], q = 1 - Math.exp(-lam * 5);
FI.GH.xs.forEach((F, i) => FI.binomPmfVec(5, FI.condQ(q, rho, F))
  .forEach((p, k) => ex[k] += FI.GH.ws[i] * p));
console.log(JSON.stringify({ s1, f1, ex, out }));
"""
eng = (ROOT / "site/assets/fi-engine.js").as_posix()
p = subprocess.run([os.environ.get("NODE", "node"), "-e", JS, eng],
                   capture_output=True, encoding="utf-8", check=True)
o = json.loads(p.stdout); X = o["out"]
print(f"Single name {o['s1']*100:.0f}bp,",
      f"first-to-default {o['f1']*100:.0f}bp")
print("Defs       MC  Integ  No hdg     FTD   5 CDS"
      " (KRW 100 million)")
def show(tag, xs, ex):
    m = [sum(x[i] for x in xs) / len(xs) for i in (1, 2, 3)]
    print(f"{tag:<6} {len(xs)/50:>5.1f}% {ex*100:>5.1f}%"
          + "".join(f"{y+0:>8.1f}" for y in m))
for k in range(6):
    show(f"{k}", [x for x in X if x[0] == k], o["ex"][k])
show("2+", [x for x in X if x[0] > 1], sum(o["ex"][2:]))
show("all", X, 1)

load = lambda n: json.loads(
    (ROOT / "site/data" / n).read_text(encoding="utf-8"))["data"]
E, fund = load("fi_etf_stats.json"), load("fi_sofr.json")["rows"][-1][1] + 1
print(f"\nTRS funding rate = SOFR + 1.00% = {fund:.2f}%")
print("Receiver P&L on a notional of 100 (KRW 100 million units)")
for t in ("HYG", "LQD", "EMB", "AGG"):
    x = (E[t][-1][1] / E[t][-253][1] - 1) * 100
    print(f"{t} 1y price return {x:+.2f}%, receiver {x-fund:+.2f}")
