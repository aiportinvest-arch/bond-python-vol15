# Aplica dec a la curva real del Tesoro de EE. UU. a 5 años y
# cuenta ventanas de 3 meses. Cambio de spread 0,
# pendiente = (5 años − 3 años) ÷ 2; si es negativa, 0.
import sys
from pathlib import Path
from statistics import mean, stdev
HERE = Path(__file__).resolve().parent
sys.path[:0] = [str(HERE)] + [str(HERE.parent / d)
                              for d in ("ch21", "ch31")]
from ch21_screen_host import screen
from ch31_etf_data import load, root
from ch33_split_synth import dec

rt = root("ch33/out/ch33_history.txt")
C = load(rt, "fi_curves")
i3, i5 = (1 + C["tenors"].index(k) for k in ("3Y", "5Y"))

def windows(rows, step, floor=0):
    out = []
    for a, b in zip(rows, rows[step:]):
        if None in (a[i3], a[i5], b[i5]): continue
        dy, sl = (b[i5] - a[i5]) * 100, (a[i5] - a[i3]) / 200
        p, s, t = dec(a[i5] / 100, dy, 0, max(floor, sl))
        out.append(dict(d0=a[0], d1=b[0], y=a[i5], dy=dy, sl=sl,
                        cr=p["Carry"] + p["Rolldown"], rt=p["Tasa"],
                        tot=t))
    return out

avg = lambda w, k: mean(x[k] for x in w)
neg = lambda w: sum(x["tot"] < 0 for x in w) / len(w)
for nm, rows, step in (("Diario, 63 ruedas", C["rows"], 63),
                       ("Fin de mes, 3 meses", C["long"]["rows"], 3)):
    w = windows(rows, step); lo = min(w, key=lambda x: x["tot"])
    print(f"[{nm}] {len(w)} ventanas,"
          f" {w[0]['d0']} a {w[-1]['d1']}")
    print(f"  Media: carry+rolldown {avg(w, 'cr'):+.2%},"
          f" tasa {avg(w, 'rt'):+.2%}, negativas {neg(w):.1%}")
    print(f"  Desv. est. del cambio de tasa"
          f" {stdev(x['dy'] for x in w):.0f}bp,"
          f" mínimo {lo['d0'][:7]} {lo['tot']:+.2%}"
          f" ({lo['dy']:+.0f}bp)")

L = windows(C["long"]["rows"], 3)
print("[Por rendimiento inicial]"
      " ventanas, carry+rolldown, negativas, mínimo")
for a, b in ((0, 1), (1, 3), (3, 5), (5, 10)):
    g = [x for x in L if a <= x["y"] < b]
    print(f"  {f'{a}-{b}%':<5} {len(g):4d} {avg(g, 'cr'):+.2%}"
          f" {neg(g):.0%} {min(x['tot'] for x in g):+.2%}")
inv = [[x for x in windows(C["long"]["rows"], 3, f)
        if x["sl"] < 0] for f in (0, -1)]
print(f"[Curva invertida, {len(inv[0])} ventanas] carry+rolldown:"
      f" pantalla {avg(inv[0], 'cr'):+.2%},"
      f" pendiente sin ajustar {avg(inv[1], 'cr'):+.2%}")
o = screen(rt, "D03")
print("[Pantalla D03]", " ".join(f"{x:+.3%}" for x in o["kpis"]))
for r in o["table"][0][1:]:
    print(f"  {r[1]} {r[3]:+.0f}bp {r[4]:+.2%} {r[5]:+.2%}"
          f" {r[6]['v']:+.2%} {r[0]}")
