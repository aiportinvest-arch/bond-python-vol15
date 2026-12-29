# Umbrales, pérdida esperada y probabilidad de default a varios años
# a partir de la matriz de transición a 1 año del libro de texto
from statistics import NormalDist

GR = ["AAA", "AA", "A", "BBB", "BB", "B", "CCC", "D"]
HULL = {"AAA": [89.83, 9.37, .55, .05, .11, .03, .05, 0],
        "AA": [.52, 90.07, 8.69, .53, .05, .08, .02, .02],
        "A": [.03, 1.77, 91.94, 5.62, .37, .15, .02, .07],
        "BBB": [.01, .10, 3.59, 91.46, 3.93, .61, .11, .17],
        "BB": [.01, .03, .12, 5.35, 85.43, 7.28, .69, .66],
        "B": [0, .03, .09, .19, 5.28, 85.54, 5.30, 3.55],
        "CCC": [0, 0, .13, .19, .69, 13.69, 43.64, 26.82]}
SPD = [.4, .6, .9, 1.5, 3, 5, 10]  # spreads ilustrativos de pantalla (%)
ppf = NormalDist().inv_cdf

print("[1] Umbral: cola cercana (pantalla) / desde el mejor"
      " / desde el peor")
for g, j in (("BBB", 1), ("BBB", 4), ("BBB", 7), ("AAA", 1), ("AAA", 2)):
    l, r = sum(HULL[g][:j]) / 100, sum(HULL[g][j:]) / 100
    a, b = ppf(1 - l), ppf(r)
    print(f"  {g:3} | {GR[j]:3} {a if l < r else b:+.4f} {a:+.4f} {b:+.4f}")
print("[2] Suma de fila y pérdida esperada a 1 año (%)"
      " = migración + default")
for i, (g, r) in enumerate(HULL.items()):
    mig = sum(p * 4.5 * (s - SPD[i]) for p, s in zip(r, SPD)) / 100
    dft = r[7] * 40 / 100               # tasa de recuperación 60%
    print(f"  {g:3} {sum(r):6.2f}  {mig + dft:6.3f} = {mig:+.3f} + {dft:.3f}")

def power(P, n):
    A = P
    for _ in range(n - 1):
        A = [[sum(x * P[k][j] for k, x in enumerate(r)) for j in range(8)]
             for r in A]
    return A

D = [[0] * 7 + [1]]                     # default: estado absorbente
norm = [[x / sum(r) for x in r] for r in HULL.values()] + D
raw = [[x / 100 for x in r] for r in HULL.values()] + D
print("[3] PD acumulada BBB: filas normalizadas / sin ajustar"
      " / 1-(1-p)^n")
for n in (1, 5, 10):
    print(f"  Año {n:2d}  {power(norm, n)[3][7]:.2%}"
          f"  {power(raw, n)[3][7]:.2%}"
          f"  {1 - (1 - 0.0017) ** n:.2%}")
