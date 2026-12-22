# 실제 곡선으로 C12 를 다시 계산해 화면과 맞추고, 헤지를 표본 밖에서 시험한다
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
WGT = np.array([0, .1, 0, .2, 0, .2, 0, .5])    # 2·5·10·30년

def fit(dY, y):                         # 요인과 두 헤지의 만기별 1bp 손익
    e, V = np.linalg.eigh(np.cov(dY, rowvar=False))
    e, V = e[::-1], V[:, ::-1]
    y = y / 100
    u = (1 - (1 + y / 2) ** (-2 * MATS)) / y / 1e4
    dv, i = WGT * u, [1, 5]             # i: 2년과 10년의 자리
    dur, pca = np.zeros(8), np.zeros(8)
    dur[5] = dv.sum()
    pca[i] = np.linalg.solve(V[i, :2].T, dv @ V[:, :2])
    return e, V, u, dv, dur, pca

def line(name, p):
    w = int(p.argmin())
    print(f"  {name}  표준편차 {p.std(ddof=1) * 1e4:4.1f}bp  최악 "
          f"{p[w] * 1e4:+7.1f}bp ({DAY[len(DAY) - len(p) + w]})")

NAMES, X = ("헤지 없음", "듀레이션", "PCA     "), DY[-250:]
e, V, u, dv, dur, pca = fit(X, Y[-1])
sh = (dv @ V) ** 2 * e / ((dv @ V) ** 2 * e).sum()
print("요인 몫", " / ".join(f"{x:.1%}" for x in e[:4] / e.sum()),
      "| 포트 위험 몫", " / ".join(f"{x:.1%}" for x in sh[:3]))
print("평행 이동과 첫 요인의 코사인", f"{abs(V[:, 0].sum()) / 8 ** .5:.3f}")
print("매도 액면(포트 100당): 듀레이션 헤지 10년", f"{dur[5] / u[5] * 100:.1f}",
      "| PCA 2년", f"{pca[1] / u[1] * 100:.1f}, 10년 {pca[5] / u[5] * 100:.1f}")
P = [-X @ dv, -X @ (dv - dur), -X @ (dv - pca)]
[line(n, p) for n, p in zip(NAMES, P)]
k = screen(ROOT, "C12")["kpis"]
mine = [e[0] / e.sum(), e[:3].sum() / e.sum(), 1 - sh[0],
        1 - P[2].std() / P[1].std()]
print("화면 결과 칸", " / ".join(f"{x:.2%}" for x in k),
      f"| 최대 차이 {max(abs(a - b) for a, b in zip(mine, k)):.0e}")
for win in (60, 120, 250):              # 어제까지의 win 일로 정한 헤지를 오늘에
    Q = []
    for t in range(250, len(DY)):
        _, _, _, dv, dur, pca = fit(DY[t - win:t], Y[t])
        Q.append([-DY[t] @ dv, -DY[t] @ (dv - dur), -DY[t] @ (dv - pca)])
    print(f"표본 밖 {len(Q)}일, 추정 창 {win}일")
    [line(n, p) for n, p in list(zip(NAMES, np.array(Q).T))[1:]]
