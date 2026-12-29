# Compare the Vasicek formula with the exact quantile for a finite
# number of names (textbook inputs)
import math
from statistics import NormalDist

ND = NormalDist()
N, ppf = ND.cdf, ND.inv_cdf

def vasicek(q, rho, x):                 # fi-engine.js:253
    return N((ppf(q) + math.sqrt(rho) * ppf(x)) / math.sqrt(1 - rho))

def exact(n, q, rho, x, m=4000):
    """x-quantile of the default count: conditional binomials mixed
    over the factor, which is split into m cells"""
    F = [-8 + 16 * (i + 0.5) / m for i in range(m)]
    W = [ND.pdf(f) * 16 / m for f in F]
    P = [N((ppf(q) - math.sqrt(rho) * f) / math.sqrt(1 - rho))
         for f in F]
    cum = 0.0
    for k in range(n + 1):
        c = math.lgamma(n + 1) - math.lgamma(k + 1) - math.lgamma(n - k + 1)
        cum += sum(w * math.exp(c + k * math.log(p)
                                + (n - k) * math.log1p(-p))
                   for w, p in zip(W, P))
        if cum >= x:
            return k, cum

print("Input             Worst PD  Worst loss  Credit VaR")
for lab, q, rho, x, R in (
        ("Base case", .02, .1, .999, .6),
        ("Correlation 30%", .02, .3, .999, .6),
        ("Confidence 99%", .02, .1, .99, .6),
        ("Recovery 40%", .02, .1, .999, .4),
        ("Recovery 0%", .02, .1, .999, 0),
        ("Recovery 80%", .02, .1, .999, .8)):
    w = vasicek(q, rho, x)
    print(f"{lab:15} {w:10.2%} {w * (1 - R) * 100:11.2f}"
          f" {(w - q) * (1 - R) * 100:11.2f}")
print("99.9% quantile by number of names"
      " (recovery 60%, loss per 100 face)")
for n in (20, 50, 200, 1000):
    k, c = exact(n, .02, .1, .999)
    print(f"{n:5d} names  defaults {k:3d}  loss {k / n * 40:5.2f}"
          f"  cum. prob. {c:.5f}")
