# Recalcula la pantalla P05 de evaluación de desempeño con datos
# reales de ETF (últimas 52 semanas).
import sys
from pathlib import Path
from statistics import mean, stdev
HERE = Path(__file__).resolve().parent
sys.path[:0] = [str(HERE)] + [str(HERE.parent / d)
                              for d in ("ch21", "ch31")]
from ch21_screen_host import screen
from ch31_etf_data import Etf, NAME, W0, root
from ch35_fee_synth import cum, net

rt = root("ch35/out/ch35_perf.txt")
E = Etf(rt)
BM = {"Aseguradora": "IEF", "Casa de bolsa": "357870",
      "Gestora": "273130", "Fondo de pensiones": "TIP",
      "Particular": "SHY"}
R = {c: E.weekly(E.px(c)) for c in {*W0, *BM.values()}}
wk = sorted(set.intersection(*map(set, R.values())))[-53:]

def port(every=4):  # a los pesos objetivo cada every semanas
    w, out = dict(W0), []
    for t, k in enumerate(wk, 1):
        v = {c: w[c] * (1 + R[c][k]) for c in w}
        g = sum(v.values()); out.append(g - 1)
        w = {c: x / g for c, x in v.items()} if t % every else dict(W0)
    return out

rp = port(); pn = net(rp, 24, 52)
print(f"{len(wk)} semanas {wk[0]} ~ {wk[-1]}")
print(f"Antes de costos {cum(rp):+.2%},"
      f" después de costos {cum(pn):+.2%}")
print("Rend. del índice, exceso anual, tracking error,"
      " ratio de información")
for t, c in BM.items():
    b = [R[c][k] for k in wk]
    e = [x - y for x, y in zip(pn, b)]
    ex, te = mean(e) * 52, stdev(e) * 52 ** .5
    print(f"  {cum(b):+.2%} {ex:+.2%} {te:.2%} {ex / te:+.2f}"
          f" {t} ({NAME.get(c, c)})")
print("Rebalanceo:", ", ".join(
      f"{n} {cum(net(port(k), 24, 52)):+.3%}"
      for n, k in (("semanal", 1), ("13 semanas", 13),
                   ("ninguno", 999))))

ret = {c: cum([R[c][k] for k in wk]) for c in R}
at = {c: W0[c] * (ret[c] - ret["IEF"]) for c in W0}
print("[Atribución por asignación]",
      " ".join(f"{x * 100:+.2f}" for x in at.values()))
print(f"  suma {sum(at.values()):+.2%}, diferencia acumulada"
      f" antes de costos {cum(rp) - ret['IEF']:+.2%}")

D = {c: E.dur(c)[0] for c in {*W0, "IEF"}}
def y3(d):  # último bono del Tesoro coreano a 3 años hasta ese día
    return E.y3[max(x for x in E.y3 if x <= d.replace("-", ""))]
dk = y3(wk[-1]) - y3(wk[0])
print(f"[Efecto tasas] Tesoro coreano a 3 años {dk * 100:+.0f}bp,"
      f"\n  diferencia de duración"
      f" {sum(W0[c] * D[c] for c in W0) - D['IEF']:+.2f} años")
for tag, m in (("pantalla", "2025-12"),
               ("fin de mes previo", "2025-11")):
    du = E.y10["2026-11"] - E.y10[m]
    f = lambda c: -D[c] * (dk if E.is_kr(c) else du) / 100
    a, b = sum(W0[c] * f(c) for c in W0), f("IEF")
    print(f"  inicio {m} ({tag}): EE. UU. 10 años"
          f" {du * 100:+.0f}bp,"
          f"\n    cartera {a:+.2%}, IEF {b:+.2%},"
          f" diferencia {a - b:+.2%}")
k = screen(rt, "P05")["kpis"]
print("[Pantalla]", *(f"{x:+.2%}" for x in k[:4]), f"{k[4]:.2f}")
