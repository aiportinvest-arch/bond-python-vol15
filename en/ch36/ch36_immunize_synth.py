"""Chapter 36: port the immunization screen's formulas and feed
in cases the screen does not cover. All inputs are assumptions
(liability 100, flat 4%, two zero-coupon assets)."""
from math import exp
L0 = 100 * exp(-0.04 * 5)          # present value of the liability

def surplus(d1, dL, d2, A1=2, A2=10):
    """Surplus after shocks (bp) to short asset, liability, long asset."""
    w = min(1, max(0, (5 - A1) / (A2 - A1)))
    f = lambda d, T: L0 * exp(-d / 1e4 * T)
    asset = (1 - w) * f(d1, A1) + w * f(d2, A2)
    return asset - f(dL, 5), w

w = surplus(0, 0, 0)[1]
print(f"Liability PV {L0:.2f}, long-asset weight {w:.1%}")
for s in (-200, -100, 0, 50, 100, 200):
    print(f"{s:+5d}bp surplus {surplus(s, s, s)[0]:+.4f}")

print("[1] Maturity pairs: weight, duration, variance,"
      " ±100bp surplus")
for A1, A2 in ((4, 6), (3, 7), (2, 10), (1, 30), (6, 10)):
    up, w = surplus(100, 100, 100, A1, A2)
    dn, _ = surplus(-100, -100, -100, A1, A2)
    m = (1 - w) * A1 + w * A2
    var = (1 - w) * A1**2 + w * A2**2 - m * m
    print(f"{A1}y/{A2}y {w:.1%} {m:.2f} {var:.0f}"
          f" {up:+.4f}/{dn:+.4f}")

print("[2] If the curve twists (2y, 5y, 10y shocks in bp)")
for d in ((-25, 0, 25), (25, 0, -25), (0, -25, 0)):
    print(d, f"{surplus(*d)[0]:+.4f}")

print("[3] Weights held fixed while time passes or rates move")
for t, s in ((2, 0), (3, 0), (4, 0), (0, .01), (0, -.01)):
    m1, m2 = max(2 - t, 0), 10 - t   # cash after maturity
    a, b = 0.625 * exp(-s * m1), 0.375 * exp(-s * m2)
    gap = (a * m1 + b * m2) / (a + b) - (5 - t)
    print(f"after {t}y, {s * 1e4:+.0f}bp:", f"{gap:+.3f}y")
