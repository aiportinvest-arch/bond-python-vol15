"""Ch. 27 CVA of a forward. Netting measured two ways (textbook inputs)."""
import math
from statistics import NormalDist

N = NormalDist().cdf
F0, K, RF, T, TS = 1600, 1500, 0.05, 2, (0.5, 1.5)

def exposure(strike=K, sig=0.20):   # expected exposure = DF x Black call
    out = []
    for t in TS:
        s = sig * math.sqrt(t)
        d1 = math.log(F0 / strike) / s + s / 2
        out.append(math.exp(-RF * T)
                   * (F0 * N(d1) - strike * N(d1 - s)))
    return out

def cva(ee, q=0.02, rec=0.30, cap=200):  # cap = collateral threshold
    return sum(p * (1 - rec) * min(x, cap)
               for p, x in zip((q, 1.5 * q), ee))

ee, fnd = exposure(), (F0 - K) * math.exp(-RF * T)
base = cva(ee)
print("Expected exposure", [round(x, 2) for x in ee])
print("Loss given default", [round(0.7 * x, 3) for x in ee])
print(f"Default-free {fnd:.2f} - CVA {base:.3f} = {fnd - base:.2f}")
print(f"Average loss on default {base / 0.05:.2f}")
print(f"Default prob. x2          {cva(ee, q=0.04):.3f}")
print(f"Recovery 0% / 60%         "
      f"{cva(ee, rec=0):.3f} / {cva(ee, rec=0.6):.3f}")
lo, hi = (cva(exposure(sig=s)) for s in (0.1, 0.4))
print(f"Volatility 10% / 40%      {lo:.3f} / {hi:.3f}")
for h in (200, 180, 130, 50, 0):
    print(f"Collateral threshold {h:>3}  {cva(ee, cap=h):.3f}")

flat = 25 * math.exp(-RF * T)       # offsetting trade: pays 25 at maturity
print(f"Netting, screen method (subtract from mean)  "
      f"{cva([x - flat for x in ee]):.3f}")
print(f"Netting, strike moved to 1,525               "
      f"{cva(exposure(K + 25)):.3f}")
