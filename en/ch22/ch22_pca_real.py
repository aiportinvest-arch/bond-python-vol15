# Recompute C12 from the actual curve, match it to the screen, and
# test the hedges out of sample
import json, sys
from pathlib import Path
import numpy as np
HERE = Path(__file__).resolve().parent
sys.path[:0] = [str(HERE), str(HERE.parent / "ch21")]
from ch21_screen_host import root, screen

ROOT = root("ch22_pca_real")
f = ROOT / "site" / "data" / "fi_curves.json"
ROWS = json.loads(f.read_text(encoding="utf-8"))["data"]["rows"]
Y = np.array([r[4:12] for r in ROWS], float)
DAY = [r[0] for r in ROWS[1:]]
DY = np.diff(Y, axis=0) * 100
MATS = np.array([1, 2, 3, 5, 7, 10, 20, 30])
WGT = np.array([0, .1, 0, .2, 0, .2, 0, .5])    # 2, 5, 10, 30y

def fit(dY, y):         # factors, and both hedges' 1bp P&L by maturity
    e, V = np.linalg.eigh(np.cov(dY, rowvar=False))
    e, V = e[::-1], V[:, ::-1]
    y = y / 100
    u = (1 - (1 + y / 2) ** (-2 * MATS)) / y / 1e4
    dv, i = WGT * u, [1, 5]             # i: positions of 2y and 10y
    dur, pca = np.zeros(8), np.zeros(8)
    dur[5] = dv.sum()
    pca[i] = np.linalg.solve(V[i, :2].T, dv @ V[:, :2])
    return e, V, u, dv, dur, pca

def line(name, p):
    w = int(p.argmin())
    print(f"  {name}  std dev {p.std(ddof=1) * 1e4:4.1f}bp  worst "
          f"{p[w] * 1e4:+7.1f}bp ({DAY[len(DAY) - len(p) + w]})")

NAMES, X = ("No hedge", "Duration", "PCA     "), DY[-250:]
e, V, u, dv, dur, pca = fit(X, Y[-1])
sh = (dv @ V) ** 2 * e / ((dv @ V) ** 2 * e).sum()
print("Factor shares", " / ".join(f"{x:.1%}" for x in e[:4] / e.sum()),
      "| portfolio risk shares",
      " / ".join(f"{x:.1%}" for x in sh[:3]))
print("Cosine of parallel shift and first factor",
      f"{abs(V[:, 0].sum()) / 8 ** .5:.3f}")
print("Face sold (per 100 of portfolio): duration hedge 10y",
      f"{dur[5] / u[5] * 100:.1f}",
      "| PCA 2y", f"{pca[1] / u[1] * 100:.1f},"
      f" 10y {pca[5] / u[5] * 100:.1f}")
P = [-X @ dv, -X @ (dv - dur), -X @ (dv - pca)]
[line(n, p) for n, p in zip(NAMES, P)]
k = screen(ROOT, "C12")["kpis"]
mine = [e[0] / e.sum(), e[:3].sum() / e.sum(), 1 - sh[0],
        1 - P[2].std() / P[1].std()]
print("Screen result cells", " / ".join(f"{x:.2%}" for x in k),
      "| max difference",
      f"{max(abs(a - b) for a, b in zip(mine, k)):.0e}")
# apply to today the hedge set on the win days through yesterday
for win in (60, 120, 250):
    Q = []
    for t in range(250, len(DY)):
        _, _, _, dv, dur, pca = fit(DY[t - win:t], Y[t])
        Q.append([-DY[t] @ dv, -DY[t] @ (dv - dur),
                  -DY[t] @ (dv - pca)])
    print(f"Out of sample {len(Q)} days, estimation window {win} days")
    [line(n, p) for n, p in list(zip(NAMES, np.array(Q).T))[1:]]
