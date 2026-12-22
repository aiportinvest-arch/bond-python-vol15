# 교재 1년 등급 이동 행렬로 임계값·기대손실·여러 해 부도확률을 구한다
from statistics import NormalDist

GR = ["AAA", "AA", "A", "BBB", "BB", "B", "CCC", "D"]
HULL = {"AAA": [89.83, 9.37, .55, .05, .11, .03, .05, 0],
        "AA": [.52, 90.07, 8.69, .53, .05, .08, .02, .02],
        "A": [.03, 1.77, 91.94, 5.62, .37, .15, .02, .07],
        "BBB": [.01, .10, 3.59, 91.46, 3.93, .61, .11, .17],
        "BB": [.01, .03, .12, 5.35, 85.43, 7.28, .69, .66],
        "B": [0, .03, .09, .19, 5.28, 85.54, 5.30, 3.55],
        "CCC": [0, 0, .13, .19, .69, 13.69, 43.64, 26.82]}
SPD = [.4, .6, .9, 1.5, 3, 5, 10]       # 화면의 설명용 스프레드(%)
ppf = NormalDist().inv_cdf

print("[1] 임계값: 가까운 꼬리(화면) / 좋은 쪽부터 / 나쁜 쪽부터")
for g, j in (("BBB", 1), ("BBB", 4), ("BBB", 7), ("AAA", 1), ("AAA", 2)):
    l, r = sum(HULL[g][:j]) / 100, sum(HULL[g][j:]) / 100
    a, b = ppf(1 - l), ppf(r)
    print(f"  {g:3} | {GR[j]:3} {a if l < r else b:+.4f} {a:+.4f} {b:+.4f}")
print("[2] 줄 합과 1년 기대손실(%) = 등급 이동 몫 + 부도 몫")
for i, (g, r) in enumerate(HULL.items()):
    mig = sum(p * 4.5 * (s - SPD[i]) for p, s in zip(r, SPD)) / 100
    dft = r[7] * 40 / 100               # 회수율 60%
    print(f"  {g:3} {sum(r):6.2f}  {mig + dft:6.3f} = {mig:+.3f} + {dft:.3f}")

def power(P, n):
    A = P
    for _ in range(n - 1):
        A = [[sum(x * P[k][j] for k, x in enumerate(r)) for j in range(8)]
             for r in A]
    return A

D = [[0] * 7 + [1]]                     # 부도는 흡수 상태
norm = [[x / sum(r) for x in r] for r in HULL.values()] + D
raw = [[x / 100 for x in r] for r in HULL.values()] + D
print("[3] BBB 누적 부도확률: 줄 합 맞춤 / 그대로 / 1-(1-p)^n")
for n in (1, 5, 10):
    print(f"  {n:2d}년  {power(norm, n)[3][7]:.2%}  {power(raw, n)[3][7]:.2%}"
          f"  {1 - (1 - 0.0017) ** n:.2%}")
