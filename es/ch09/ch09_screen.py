# Ejecuta la pantalla A10 y la compara con el árbol de
# ch09_tree_synth.py
from math import exp
from ch09_host import load, screen
from ch09_tree_synth import cb_tree

# clave en los datos: aviso de decisión de emitir bonos convertibles
NOMBRES = {"\uc804\ud658\uc0ac\ucc44\uad8c\ubc1c\ud589\uacb0\uc815":
           "Decisión de emitir convertibles"}

print("Caso: teórico en pantalla, bono, opción | teórico en Python")
for name, o, k in [
        ("Valores iniciales", {}, {}),
        ("60 pasos", {"n": 60}, {"n": 60}),
        ("Tasa de riesgo 5%", {"lam": 5}, {"lam": 0.05}),
        ("Put 105", {"put": 105}, {"put": 105}),
        ("Reajuste 70%, acción 35", {"refix": 70, "S0": 35},
         {"refix": 0.7, "S0": 35}),
        ("3 años, cupón 2%", {"T": 3, "c": 2}, {"T": 3})]:
    s = screen("A10", **o)[0]
    cpn = sum(2 * exp(-0.06 * t) for t in (1, 2, 3)) if "c" in o else 0
    py = cb_tree(**k)[0] + cpn     # el VP del cupón se suma aparte
    print(f"{name}: {s['cb']}, {s['bf']}, {s['ov']} | {py:.3f}")

x = [r[1] for r in load("fi_etf_stats")["CWB"]]
y = [x[i] / x[i - 250] - 1 for i in range(250, len(x))]
q = [x[i] / x[i - 60] - 1 for i in range(60, len(x))]
print(f"CWB, {len(x)} ruedas: 250 días {min(y):+.1%} a {max(y):+.1%},",
      f"mínimo a 60 días {min(q):+.1%}")
print("Número de avisos",
      {NOMBRES.get(a, a): b for a, b in
       load("fi_mezz")["counts_page1"].items()})
print("Emisiones CB", load("fi_market_map")["mezz"]["CB"])
