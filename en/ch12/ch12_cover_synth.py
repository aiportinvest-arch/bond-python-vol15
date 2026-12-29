# ch12_cover_synth.py — rewrites the A17 (covered bond) formulas in
# Python and adds the fall in collateral value that the screen leaves
# out. Inputs are illustrative assumptions.
import math

LAM, RI, T, RF = 0.02, 0.40, 5, 0.04

def cov_rec(ri, oc):                # fi-engine.js:123
    return ri + (1 - ri) * min(1, oc)

def price(rec, lam=LAM, rf=RF, c=4.0):      # A17.js:53
    alive = dead = 0.0              # paid on survival / on default
    for t in range(1, T + 1):
        s, s0 = math.exp(-lam * t), math.exp(-lam * (t - 1))
        alive += c * s * math.exp(-rf * t)
        dead += 100 * rec * (s0 - s) * math.exp(-rf * (t - .5))
    return alive + 100 * math.exp(-(lam + rf) * T), dead

print("[1] ratio   recov.  spread   price   loss")
for oc in (0.5, 0.8, 1.0, 1.05):
    r = cov_rec(RI, oc)
    print(f"    {oc:5.0%}   {r:6.1%}  {LAM * (1 - r) * 1e4:4.0f}bp"
          f"  {sum(price(r)):6.2f}  {100 * (1 - r):5.1f}")

def free(m=0.0):                    # default-free bond
    y = RF + m
    return (sum(4 * math.exp(-y * t) for t in range(1, T + 1))
            + 100 * math.exp(-y * T))

def spread_of(p):                   # price -> spread (bp)
    lo, hi = -0.05, 0.10
    for _ in range(80):
        m = (lo + hi) / 2
        lo, hi = (m, hi) if free(m) > p else (lo, m)
    return lo * 1e4

print(f"[2] Default-free bond {free():.2f}")
for name, r in (("Recovery 100%", 1.0), ("Unsecured 40%", RI)):
    a, d = price(r)
    print(f"    {name}: survival {a:.2f} + default {d:.2f}"
          f" = {a + d:.2f}, {spread_of(a + d):.1f}bp")
print("[3] Recovery/spread (bp) by fall in collateral value"
      " at default")
H = (0, 0.1, 0.2, 0.3)
print("     " + "".join(f"{h:>11.0%}" for h in H))
for oc in (1.0, 1.05, 1.2, 1.4):
    rs = [cov_rec(RI, oc * (1 - h)) for h in H]
    print(f"{oc:5.0%}" + "".join(
        f"{r:7.1%}/{LAM * (1 - r) * 1e4:3.0f}" for r in rs))
