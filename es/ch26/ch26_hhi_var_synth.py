"""Cap. 26: reescribe HHI, VaR y ES. Los retornos son sintéticos."""
import math, random
from statistics import NormalDist, mean, stdev

# (sector, calificación, plazo residual, peso %):
# ejemplo de 12 posiciones de la pantalla
HOLD = [("Soberano", "AAA", 10, 15), ("Soberano", "AAA", 3, 10),
        ("Financiero", "AAA", 3, 8), ("Financiero", "AA", 5, 8),
        ("Corporativo", "AA", 5, 12), ("Corporativo", "A", 3, 10),
        ("Corporativo", "BBB", 2, 7), ("Financiero", "AA", 2, 6),
        ("Titulizado", "AAA", 7, 9), ("Titulizado", "A", 1, 5),
        ("Corporativo", "AA", 7, 6), ("Financiero", "A", 2, 4)]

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
KEYS = {"Emisor": lambda i, h: i, "Sector": lambda i, h: h[0],
        "Calificación": lambda i, h: h[1],
        "Plazo": lambda i, h: band(h[2])}   # cortes en 2 y 5 años
# Efect. = número efectivo de grupos (1 / HHI)
print("Criterio     HHI    Efect. Peso máx.")
for name, key in KEYS.items():
    g = {}
    for i, h in enumerate(HOLD):
        g[key(i, h)] = g.get(key(i, h), 0) + h[3]
    x = hhi(list(g.values()))
    print(f"{name:<12} {x:.3f}  {1 / x:5.1f}  {max(g.values())}%")

rng = random.Random(3)   # 0.3% diario, a veces movimientos de 1.0%
print("\n99%, 10 días      VaR/ES hist.    VaR/ES norm.")
for p in (0.0, 0.02, 0.05):
    r = [rng.gauss(0, 0.010 if rng.random() < p else 0.003)
         for _ in range(500)]
    a, b = var_es(r), var_es(r, normal=True)
    print(f"Mov. grande {p:3.0%}   {a[0]:.2%} / {a[1]:.2%}"
          f"   {b[0]:.2%} / {b[1]:.2%}")
