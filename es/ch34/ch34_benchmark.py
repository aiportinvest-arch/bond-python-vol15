# Recalcula la pantalla D05 (comparación con el benchmark)
# con precios de ETF de fin de mes.
import sys
from pathlib import Path
from statistics import mean, stdev
HERE = Path(__file__).resolve().parent
sys.path[:0] = [str(HERE)] + [str(HERE.parent / d)
                              for d in ("ch21", "ch31")]
from ch21_screen_host import screen
from ch31_etf_data import load, root

rt = root("ch34/out/ch34_benchmark.txt")
ES = load(rt, "fi_etf_stats")

def monthly(sym):  # precio de fin de mes → rendimiento mensual
    m = {d[:7]: p for d, p in ES[sym]}
    k = sorted(m)
    return {b: m[b] / m[a] - 1 for a, b in zip(k, k[1:])}

def cum(r):
    v = 1
    for x in r: v *= 1 + x
    return v - 1

def compare(w, bm, n=24, fee=24):
    R, B = {s: monthly(s) for s in w}, monthly(bm)
    ks = sorted(B)[-n:]
    g = [sum(x * R[s][k] for s, x in w.items()) for k in ks]
    cut = (1 - fee / 1e4) ** (1 / 12)
    p, b = [(1 + x) * cut - 1 for x in g], [B[k] for k in ks]
    e = [x - y for x, y in zip(p, b)]
    ex, te = mean(e) * 12, stdev(e) * 12 ** .5
    roll = [cum(p[i:i + 12]) - cum(b[i:i + 12])
            for i in range(n - 11)]
    return dict(p=cum(p), g=cum(g), b=cum(b), ex=ex, te=te,
                ir=ex / te if te > 0 else 0, roll=roll)

line = lambda q: (f"exceso {q['ex']:+.2%},"
                  f" error de seguimiento {q['te']:.2%},"
                  f" ratio de información {q['ir']:.2f}")
W = {"IEF": .5, "LQD": .3, "HYG": .2}
r = compare(W, "AGG"); q = r["roll"]
print(f"24 meses: con costos {r['p']:+.2%},"
      f" sin costos {r['g']:+.2%}, AGG {r['b']:+.2%}")
print(f"Ventanas de 12 meses: supera en {sum(x > 0 for x in q)}"
      f" de {len(q)},"
      f" {min(q) * 100:+.2f} ~ {max(q) * 100:+.2f} pp")
for n in (12, 24, 35):
    print(f"  {n} meses:", line(compare(W, "AGG", n)))
for bm in ("BND", "IEF"):
    print(f"  vs. {bm}:", line(compare(W, bm)))
se = r["te"] / 2 ** .5  # muestra de 2 años
print(f"Error estándar del exceso anual {se:.2%}"
      f" → t = {r['ex'] / se:.2f}")
print("IEF al 100% comparado con IEF")
for fee in (24, 1):
    q = compare({"IEF": 1}, "IEF", fee=fee)
    print(f"  comisión {fee} pb: exceso {q['ex']:+.4%},"
          f" error de seguimiento {q['te']:.5%},"
          f" ratio de información {q['ir']:.2f}")
for tag, over in (("valores iniciales", {}),
                  ("IEF 100% vs. IEF", dict(
                      w1=100, w2=0, w3=0, bm="IEF"))):
    k = screen(rt, "D05", **over)["kpis"][3:6]
    print(f"[Pantalla, {tag}]",
          line(dict(zip(("ex", "te", "ir"), k))))
