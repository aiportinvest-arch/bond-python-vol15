"""Capítulo 36: aplica por plazo los cambios reales de la curva
de bonos del Tesoro de EE. UU."""
import json, os, sys
from math import exp
from pathlib import Path
R = os.environ.get("AIPORT_ROOT")
if not R:
    print("Falta AIPORT_ROOT. Consulta ch36/out/.")
    sys.exit(2)
C = json.loads((Path(R) / "site/data/fi_curves.json")
               .read_text(encoding="utf-8"))["data"]
L0 = 100 * exp(-0.2)
f = lambda d, T: L0 * exp(-d * T)

def study(rows, step, name):
    par, act, sho, info = [], [], [], []
    for a, b in zip(rows, rows[step:]):
        p = [(a[i], b[i]) for i in (5, 7, 9)]
        if any(None in x for x in p): continue
        d2, d5, d10 = ((y - x) / 100 for x, y in p)
        port = lambda s, l: (0.625 * f(s, 2)
                             + 0.375 * f(l, 10))
        par.append(port(d5, d5) - f(d5, 5))    # como la pantalla
        act.append(port(d2, d10) - f(d5, 5))   # real por plazo
        sho.append(f(d2, 2) - f(d5, 5))        # solo activo corto
        info.append((a[0], b[0], d2, d5, d10))
    n = len(act); neg = sum(x < 0 for x in act) / n
    print(f"[{name}] {rows[0][0]} a {rows[-1][0]}, {n} ventanas")
    for k, v in (("Supuesto paralelo", par),
                 ("Real por plazo", act),
                 ("Solo activo corto", sho)):
        print(f"  {k + ':':<18} {min(v):+.4f} a {max(v):+.4f}")
    a, b, *d = info[act.index(min(act))]
    print(f"  Ventanas con real por plazo negativo: {neg:.0%}")
    print(f"  Peor ventana {a}→{b}\n   ",
          " ".join(f"{x * 1e4:+.0f} pb" for x in d))

study(C["rows"], 63, "63 días hábiles")
study(C["long"]["rows"], 3, "3 meses, fin de mes")
