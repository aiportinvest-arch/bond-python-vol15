"""Ch. 26: rewrite the HHI and VaR/ES formulas. Returns are synthetic."""
import math, random
from statistics import NormalDist, mean, stdev

# (sector, rating, years to maturity, weight %): the screen's
# 12-holding example
HOLD = [("Govt", "AAA", 10, 15), ("Govt", "AAA", 3, 10),
        ("Fin", "AAA", 3, 8), ("Fin", "AA", 5, 8),
        ("Corp", "AA", 5, 12), ("Corp", "A", 3, 10),
        ("Corp", "BBB", 2, 7), ("Fin", "AA", 2, 6),
        ("ABS", "AAA", 7, 9), ("ABS", "A", 1, 5),
        ("Corp", "AA", 7, 6), ("Fin", "A", 2, 4)]

def hhi(w):
    return sum((x / sum(w)) ** 2 for x in w)

def var_es(r, h=10, al=0.99, normal=False):
    k = math.sqrt(h)
    if normal:
        z, m, s = NormalDist().inv_cdf(al), mean(r), stdev(r)
        es = s * k * NormalDist().pdf(z) / (1 - al)
        return -m * h + z * s * k, -m * h + es
    loss = sorted(-x for x in r)
    v = loss[max(0, math.ceil(al * len(loss)) - 1)]
    return v * k, mean(x for x in loss if x >= v) * k

band = lambda t: 0 if t <= 2 else 1 if t <= 5 else 2
KEYS = {"Issuer": lambda i, h: i, "Sector": lambda i, h: h[0],
        "Rating": lambda i, h: h[1],
        "Maturity": lambda i, h: band(h[2])}   # cut at 2y and 5y
print("By       HHI    Eff.N  Max wt")
for name, key in KEYS.items():
    g = {}
    for i, h in enumerate(HOLD):
        g[key(i, h)] = g.get(key(i, h), 0) + h[3]
    x = hhi(list(g.values()))
    print(f"{name:<8} {x:.3f}  {1 / x:5.1f}  {max(g.values())}%")

rng = random.Random(3)   # 0.3% daily moves, occasionally 1.0%
print("\n10-day 99%      Hist VaR/ES     Normal VaR/ES")
for p in (0.0, 0.02, 0.05):
    r = [rng.gauss(0, 0.010 if rng.random() < p else 0.003)
         for _ in range(500)]
    a, b = var_es(r), var_es(r, normal=True)
    print(f"Big moves {p:3.0%}   {a[0]:.2%} / {a[1]:.2%}"
          f"   {b[0]:.2%} / {b[1]:.2%}")
