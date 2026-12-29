# ch19_swap_asw.py - recompute the interest rate swap (A29) and the
# asset swap (A31). Initial screen values (fixed 4.5%, flat curve 4%,
# 5y, semiannual, notional 100).
from math import exp, pi, sqrt
from numpy.polynomial.hermite import hermgauss

GH = [(x * sqrt(2), w / sqrt(pi)) for x, w in zip(*hermgauss(60))]

def ann(r, T=5, f=2):                     # sum of accrual x discount
    return sum(exp(-r * k / f) / f for k in range(1, int(T * f) + 1))

def pv(K, r, T=5):                        # value to the fixed payer
    return 100 * (1 - exp(-r * T) - K * ann(r, T))

K, r = 0.045, 0.04
fix, flt = 100 * K * ann(r), 100 * (1 - exp(-5 * r))
dv = (pv(K, r + 1e-4) - pv(K, r - 1e-4)) / 2
print(f"Floating {flt:.3f} - fixed {fix:.3f} = {pv(K, r):.4f}")
print("Par rate, 1/2/4 payments a year:",
      *(f"{(1-exp(-5*r))/ann(r, 5, f)*100:.3f}%" for f in (1, 2, 4)))
print(f"DV01 {dv:.4f}, with the curve at 5% {pv(K, 0.05):+.3f}")
print(f"Leaving out the 1/2 accrual gives {flt - 2*fix:.2f}")

print("\n t  expected  95% exp.  (exposure; rate vol 100bp a year)")
for t in range(1, 5):
    sd = 0.01 * sqrt(t)
    ee = sum(w * max(pv(K, r + sd * z, 5 - t), 0) for z, w in GH)
    print(f" {t}y   {ee:>6.3f}    {pv(K, r + 1.645*sd, 5 - t):>6.3f}")

need = 5 / dv                             # bond 100, duration 5
print(f"\nHedge notional {need:.0f}")
for d in (-0.01, 0.01):
    bond = -500 * d + 1500 * d * d        # convexity 30
    sw = (pv(K, r + d) - pv(K, r)) * need / 100
    print(f"{d*1e4:+.0f}bp: bond {bond:+.2f} swap {sw:+.2f} "
          f"total {bond+sw:+.2f}")

A = ann(r, 5, 1)
ps = 5 * A + 100 * exp(-5 * r)            # 5% coupon bond
print(f"\nPrice on the swap curve {ps:.3f}")
print("price      ASW a  a-CDS 50bp    screen 'annual gain'")
for p in (95, 100, 102.5, 105, 110):
    a = (ps - p) / A * 100
    scr = f"{50 - a:.1f}bp" if a < 50 else "-"
    print(f"{p:>5.1f} {a:>8.1f}bp   {a - 50:>+7.1f}bp    {scr:>8}")
