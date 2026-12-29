# Recalcula C12 con la curva real, lo coteja con la pantalla y prueba
# las coberturas fuera de muestra
import json, sys
from pathlib import Path
import numpy as np
HERE = Path(__file__).resolve().parent
sys.path[:0] = [str(HERE), str(HERE.parent / "ch21")]
from ch21_screen_host import root, screen

ROOT = root("ch22_pca_real")
f = ROOT / "site" / "data" / "fi_curves.json"
ROWS = json.loads(f.read_text(encoding="utf-8"))["data"]["rows"]
Y, DAY = np.array([r[4:12] for r in ROWS], float), [r[0] for r in ROWS[1:]]
DY, MATS = np.diff(Y, axis=0) * 100, np.array([1, 2, 3, 5, 7, 10, 20, 30])
WGT = np.array([0, .1, 0, .2, 0, .2, 0, .5])    # 2, 5, 10 y 30 años

# factores y PyG por 1 bp y plazo de las dos coberturas
def fit(dY, y):
    e, V = np.linalg.eigh(np.cov(dY, rowvar=False))
    e, V = e[::-1], V[:, ::-1]
    y = y / 100
    u = (1 - (1 + y / 2) ** (-2 * MATS)) / y / 1e4
    dv, i = WGT * u, [1, 5]             # i: posiciones de 2 y 10 años
    dur, pca = np.zeros(8), np.zeros(8)
    dur[5] = dv.sum()
    pca[i] = np.linalg.solve(V[i, :2].T, dv @ V[:, :2])
    return e, V, u, dv, dur, pca

def line(name, p):
    w = int(p.argmin())
    print(f"  {name}  desv. est. {p.std(ddof=1) * 1e4:4.1f}bp  peor "
          f"{p[w] * 1e4:+7.1f}bp ({DAY[len(DAY) - len(p) + w]})")

NAMES, X = ("Sin cobertura", "Duración     ", "PCA          "), DY[-250:]
e, V, u, dv, dur, pca = fit(X, Y[-1])
sh = (dv @ V) ** 2 * e / ((dv @ V) ** 2 * e).sum()
print("Proporción por factor",
      " / ".join(f"{x:.1%}" for x in e[:4] / e.sum()),
      "| del riesgo de la cartera",
      " / ".join(f"{x:.1%}" for x in sh[:3]))
print("Coseno entre desplazamiento paralelo y primer factor",
      f"{abs(V[:, 0].sum()) / 8 ** .5:.3f}")
print("Nominal vendido (por 100 de cartera): cobertura de duración,",
      f"10 años {dur[5] / u[5] * 100:.1f}",
      "| PCA, 2 años", f"{pca[1] / u[1] * 100:.1f},",
      f"10 años {pca[5] / u[5] * 100:.1f}")
P = [-X @ dv, -X @ (dv - dur), -X @ (dv - pca)]
[line(n, p) for n, p in zip(NAMES, P)]
k = screen(ROOT, "C12")["kpis"]
mine = [e[0] / e.sum(), e[:3].sum() / e.sum(), 1 - sh[0],
        1 - P[2].std() / P[1].std()]
print("Resultados en pantalla", " / ".join(f"{x:.2%}" for x in k),
      "| diferencia máxima",
      f"{max(abs(a - b) for a, b in zip(mine, k)):.0e}")
# aplica a hoy la cobertura estimada con los win días hasta ayer
for win in (60, 120, 250):
    Q = []
    for t in range(250, len(DY)):
        _, _, _, dv, dur, pca = fit(DY[t - win:t], Y[t])
        Q.append([-DY[t] @ dv, -DY[t] @ (dv - dur), -DY[t] @ (dv - pca)])
    print(f"Fuera de muestra: {len(Q)} días,",
          f"ventana de estimación: {win} días")
    [line(n, p) for n, p in list(zip(NAMES, np.array(Q).T))[1:]]
