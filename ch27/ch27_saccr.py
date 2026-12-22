"""27장 SA-CCR(바젤 예시 1)과 BA-CVA 를 엔진과 맞춘다."""
import json, os, subprocess, sys
from math import exp, log, sqrt
from statistics import NormalDist

if not os.environ.get("AIPORT_ROOT"):
    print("사이트 소스가 없으면 "
          "ch27/out/ 의 출력 파일을 읽으면 된다.")
    sys.exit(2)

def sup_dur(s, e):                  # 감독 듀레이션
    return (exp(-0.05 * s) - exp(-0.05 * e)) / 0.05

a, b = 10000 * sup_dur(0, 10), 10000 * sup_dur(0, 4)
usd = sqrt(a * a + b * b - 1.4 * a * b)   # 부호가 반대인 두 거래
delta = -NormalDist().cdf(-(log(0.06 / 0.05) + 0.125) / 0.5)
eur = abs(delta * 5000 * sup_dur(1, 11))  # 스왑션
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

print(f"달러 {usd:,.0f} 유로 {eur:,.0f} 델타 {delta:.3f}")
print("시가  담보   RC   승수     EAD")
for v, c in ((60, 0), (140, 0), (20, 0), (-20, 0), (60, 100)):
    rc, m, e = ead(v, c)
    print(f"{v:>4}  {c:>4}  {rc:>3}  {m:.4f}  {e:6.1f}")
print(f"명목 절반(시가 30): EAD {ead(30, scale=0.5)[2]:.1f}")
k = ba_cva([(0.05, 3, 100), (0.03, 5, 50)])
print(f"BA-CVA 0.65K = {0.65 * k:.2f}, 나누면 {k / 0.65:.2f}")

JS = """const F = require(process.env.AIPORT_ROOT
  + '/site/assets/fi-engine.js'), s = F.saCcrEx1();
const b = F.baCvaReduced([[.05, [[3, 100]]], [.03, [[5, 50]]]]);
console.log(JSON.stringify([s.addon, s.ead, b.cap]))"""
js = json.loads(subprocess.check_output(
    [os.environ.get("NODE", "node"), "-e", JS]))
print("파이썬", [round(x, 2) for x in (ADDON, ead(60)[2], 0.65 * k)])
print("엔진  ", [round(x, 2) for x in js])
