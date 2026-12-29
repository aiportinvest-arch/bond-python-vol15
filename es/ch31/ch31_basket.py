# Recalcula la tabla comparativa de P03, la contribución al riesgo
# de P04 y los promedios por grupo de Q09.
from statistics import mean, stdev
from ch31_etf_data import Etf, NAME, W0, cross, root

E = Etf(root("ch31/out/ch31_basket.txt"))
print("[P03] Acumulado, volatilidad, caída máx., duración±error (n)")
for c in NAME:
    p = [x[1] for x in E.px(c)[-253:]]
    r = [b / a - 1 for a, b in zip(p, p[1:])]
    dd = min(x / max(p[:i + 1]) - 1 for i, x in enumerate(p))
    d, se, n = E.dur(c)
    print(f"{p[-1] / p[0] - 1:+.1%} {stdev(r) * 252 ** .5:.1%}"
          f" {dd:5.1%} {d:.2f}±{se:.2f} ({n}) {NAME[c]}")

W = {c: E.weekly(E.px(c)) for c in NAME}
weeks = sorted(set.intersection(*map(set, W.values())))[-53:]
R = [[W[c][k] for k in weeks] for c in NAME]
w, T = list(W0.values()), len(weeks)
S = [[cross(a, b) / (T - 1) for b in R] for a in R]
sw = [sum(s * x for s, x in zip(row, w)) for row in S]
var = sum(a * b for a, b in zip(w, sw))
Dp = sum(a * E.dur(c)[0] for c, a in W0.items())
print(f"[P04] {T} semanas, {weeks[0]} a {weeks[-1]}")
print("Peso, parte del riesgo")
for c, a, b in zip(NAME, w, sw):
    print(f"{a:4.0%} {a * b / var:6.1%} {NAME[c]}")
L = sorted(-sum(a * r[t] for a, r in zip(w, R))
           for t in range(T))
v95 = L[-(-95 * T // 100) - 1]  # elemento número ceil(0.95T)
tail = [x for x in L if x >= v95]
alone = sum(a * (S[i][i] * 52) ** .5 for i, a in enumerate(w))
print(f"Volatilidad {(var * 52) ** .5:.2%}"
      f" (promedio por separado {alone:.2%}),"
      f" duración {Dp:.2f}")
print(f"VaR 95% {v95:.2%}, ES {mean(tail):.2%}"
      f" ({len(tail)} semanas)")

print("[Q09] Duración por grupo: todos / sin datos de tasas de Corea")
GROUP = {"Corto plazo": "157450 214980 469830 SHY", "Agregado":
         "273130 356540 385540 436140 451540 AGG BND"}
for g, codes in GROUP.items():
    d = {c: E.dur(c)[0] for c in codes.split()}
    keep = [x for x in d.values() if x > .1]  # excluye <= 0.1 años
    us = [x for c, x in d.items() if not E.is_kr(c)]
    print(f"{g} {mean(keep):.2f} ({len(keep)} ETF)"
          f" / {mean(us):.2f} ({len(us)} ETF)")
