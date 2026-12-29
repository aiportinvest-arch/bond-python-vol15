"""Ch. 27 Match SA-CCR (Basel example 1) and BA-CVA to the engine."""
import json, os, subprocess, sys
from math import exp, log, sqrt
from statistics import NormalDist

if not os.environ.get("AIPORT_ROOT"):
    print("Without the site source, "
          "read the output files in ch27/out/ instead.")
    sys.exit(2)

def sup_dur(s, e):                  # supervisory duration
    return (exp(-0.05 * s) - exp(-0.05 * e)) / 0.05

a, b = 10000 * sup_dur(0, 10), 10000 * sup_dur(0, 4)
usd = sqrt(a * a + b * b - 1.4 * a * b)   # two trades, opposite signs
delta = -NormalDist().cdf(-(log(0.06 / 0.05) + 0.125) / 0.5)
eur = abs(delta * 5000 * sup_dur(1, 11))  # swaption
ADDON = 0.005 * (usd + eur)

def ead(v, col=0, th=50, scale=1):
    rc, pfe = max(v - col, th - col, 0), ADDON * scale
    mult = min(1, 0.05 + 0.95 * exp((v - col) / (1.9 * pfe)))
    return rc, mult, 1.4 * (rc + mult * pfe)

def ba_cva(cps, rho=0.5):
    sc = [rw * e * (1 - exp(-0.05 * m)) / 0.05 / 1.4
          for rw, m, e in cps]
    return sqrt((rho * sum(sc)) ** 2
                + (1 - rho ** 2) * sum(x * x for x in sc))

print(f"USD {usd:,.0f} EUR {eur:,.0f} delta {delta:.3f}")
print(" MTM  Coll   RC    Mult     EAD")
for v, c in ((60, 0), (140, 0), (20, 0), (-20, 0), (60, 100)):
    rc, m, e = ead(v, c)
    print(f"{v:>4}  {c:>4}  {rc:>3}  {m:.4f}  {e:6.1f}")
print(f"Half notional (MTM 30): EAD {ead(30, scale=0.5)[2]:.1f}")
k = ba_cva([(0.05, 3, 100), (0.03, 5, 50)])
print(f"BA-CVA 0.65K = {0.65 * k:.2f}, if divided {k / 0.65:.2f}")

JS = """const F = require(process.env.AIPORT_ROOT
  + '/site/assets/fi-engine.js'), s = F.saCcrEx1();
const b = F.baCvaReduced([[.05, [[3, 100]]], [.03, [[5, 50]]]]);
console.log(JSON.stringify([s.addon, s.ead, b.cap]))"""
js = json.loads(subprocess.check_output(
    [os.environ.get("NODE", "node"), "-e", JS]))
print("Python", [round(x, 2) for x in (ADDON, ead(60)[2], 0.65 * k)])
print("Engine", [round(x, 2) for x in js])
