# Compara la fórmula de Vasicek con el cuantil exacto cuando el número
# de emisores es finito (datos de entrada del libro)
import math
from statistics import NormalDist

ND = NormalDist()
N, ppf = ND.cdf, ND.inv_cdf

def vasicek(q, rho, x):                 # fi-engine.js:253
    return N((ppf(q) + math.sqrt(rho) * ppf(x)) / math.sqrt(1 - rho))

def exact(n, q, rho, x, m=4000):
    """Cuantil x del número de impagos: divide el factor en m celdas
    y mezcla las distribuciones binomiales condicionales"""
    F = [-8 + 16 * (i + 0.5) / m for i in range(m)]
    W = [ND.pdf(f) * 16 / m for f in F]
    P = [N((ppf(q) - math.sqrt(rho) * f) / math.sqrt(1 - rho))
         for f in F]
    cum = 0.0
    for k in range(n + 1):
        c = (math.lgamma(n + 1) - math.lgamma(k + 1)
             - math.lgamma(n - k + 1))
        cum += sum(w * math.exp(c + k * math.log(p)
                                + (n - k) * math.log1p(-p))
                   for w, p in zip(W, P))
        if cum >= x:
            return k, cum

print(f"{'Entrada':18} {'Tasa peor':>10} {'Pérd. peor':>10}"
      f" {'VaR créd.':>9}")
for lab, q, rho, x, R in (
        ("Valores iniciales", .02, .1, .999, .6),
        ("Correlación 30%", .02, .3, .999, .6),
        ("Confianza 99%", .02, .1, .99, .6),
        ("Recuperación 40%", .02, .1, .999, .4),
        ("Recuperación 0%", .02, .1, .999, 0),
        ("Recuperación 80%", .02, .1, .999, .8)):
    w = vasicek(q, rho, x)
    print(f"{lab:18} {w:10.2%} {w * (1 - R) * 100:10.2f}"
          f" {(w - q) * (1 - R) * 100:9.2f}")
print("Cuantil 99.9% según el número de emisores")
print("(recuperación 60%, pérdida por 100 de valor nominal)")
for n in (20, 50, 200, 1000):
    k, c = exact(n, .02, .1, .999)
    print(f"{n:5d} emisores  impagos {k:3d}"
          f"  pérdida {k / n * 40:5.2f}  prob. acum. {c:.5f}")
