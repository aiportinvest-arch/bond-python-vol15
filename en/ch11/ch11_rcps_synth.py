# ch11_rcps_synth.py — rewrites the A13 (RCPS) formulas in Python and
# adds the share-price volatility the screen leaves out.
# All inputs are illustrative assumptions.
import math
from statistics import NormalDist

N = NormalDist().cdf
# investment (KRW 100 million), redemption (%), years,
# conversion ratio, share price (KRW 10,000), discount rate
INV, RP, T, CR, S, DR = 100.0, 130.0, 3, 10.0, 12.0, 0.08

def conv(s):
    return INV * CR * s / 100

def pay(s, red=True):
    return max(INV * RP / 100, conv(s)) if red else conv(s)

def irr(cfs, lo=-0.95, hi=5.0):     # bisection
    f = lambda r: sum(c / (1 + r) ** i for i, c in enumerate(cfs))
    for _ in range(200):
        m = (lo + hi) / 2
        lo, hi = (m, hi) if f(lo) * f(m) > 0 else (lo, m)
    return (lo + hi) / 2

def irr_of(s, red=True, t=T):
    return irr([-INV] + [0] * (t - 1) + [pay(s, red)])

df = (1 + DR) ** -T
print(f"[1] redemption {INV * RP / 100 * df:.2f}"
      f"  conversion {conv(S) * df:.2f}"
      f"  IRR {irr_of(S):.4%}  break-even {RP / CR:.1f}")
print(f"[2] redemption right off: price 12 {irr_of(S, False):.2%},"
      f" price 6 {irr_of(6, False):.2%}")
print("[3] redemption year / IRR at 130% / amount needed for 9.14%")
for t in (1, 3, 5, 7):
    print(f"    {t}y  {irr_of(S, t=t):7.2%}"
          f"  {100 * (1 + irr_of(S)) ** t:6.1f}%")

def call(s0, k, t, r, vol):  # Black-Scholes call, exercise probability
    d2 = ((math.log(s0 / k) + (r - vol * vol / 2) * t)
          / (vol * math.sqrt(t)))
    c = (s0 * N(d2 + vol * math.sqrt(t))
         - k * math.exp(-r * t) * N(d2))
    return c, N(d2)

# max(130, 10S) = 130 + 10·max(S - 13, 0): redemption + 10 calls
# Today's price is set to S·df so the mean price in 3 years is 12
# P(conv) = conversion probability, right = value of redemption right
print("[4]   vol  redeem   call   total P(conv)    right")
for vol in (0.001, 0.2, 0.4, 0.8):
    c, p = call(S * df, RP / CR, T, math.log(1 + DR), vol)
    c *= CR * INV / 100
    v = INV * RP / 100 * df + c
    print(f"    {vol:5.1%} {v - c:7.2f} {c:6.2f} {v:7.2f}"
          f"  {p:6.1%}  {v - conv(S) * df:7.2f}")
