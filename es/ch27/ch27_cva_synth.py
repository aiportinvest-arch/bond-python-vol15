"""Cap. 27: CVA de un forward. Neteo medido de dos formas (datos del libro)."""
import math
from statistics import NormalDist

N = NormalDist().cdf
F0, K, RF, T, TS = 1600, 1500, 0.05, 2, (0.5, 1.5)

def exposure(strike=K, sig=0.20):   # exp. esperada = desc. x call Black
    out = []
    for t in TS:
        s = sig * math.sqrt(t)
        d1 = math.log(F0 / strike) / s + s / 2
        out.append(math.exp(-RF * T)
                   * (F0 * N(d1) - strike * N(d1 - s)))
    return out

def cva(ee, q=0.02, rec=0.30, cap=200):  # cap = umbral de colateral
    return sum(p * (1 - rec) * min(x, cap)
               for p, x in zip((q, 1.5 * q), ee))

ee, fnd = exposure(), (F0 - K) * math.exp(-RF * T)
base = cva(ee)
print("Exposición esperada", [round(x, 2) for x in ee])
print("Pérdida si hay default", [round(0.7 * x, 3) for x in ee])
print(f"Sin riesgo {fnd:.2f} - CVA {base:.3f} = {fnd - base:.2f}")
print(f"Pérdida media en default {base / 0.05:.2f}")
print(f"Prob. de default x2      {cva(ee, q=0.04):.3f}")
print("Recuperación 0% / 60%    "
      f"{cva(ee, rec=0):.3f} / {cva(ee, rec=0.6):.3f}")
lo, hi = (cva(exposure(sig=s)) for s in (0.1, 0.4))
print(f"Volatilidad 10% / 40%    {lo:.3f} / {hi:.3f}")
for h in (200, 180, 130, 50, 0):
    print(f"Umbral de colateral {h:>3}  {cva(ee, cap=h):.3f}")

flat = 25 * math.exp(-RF * T)       # operación opuesta: paga 25 al vencer
print("Neteo, método de pantalla (resta a la media)  "
      f"{cva([x - flat for x in ee]):.3f}")
print("Neteo, strike trasladado a 1,525              "
      f"{cva(exposure(K + 25)):.3f}")
