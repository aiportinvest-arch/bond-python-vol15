# 바시첵 식과 '종목 수가 유한할 때'의 정확한 분위를 견준다(교재 입력)
import math
from statistics import NormalDist

ND = NormalDist()
N, ppf = ND.cdf, ND.inv_cdf

def vasicek(q, rho, x):                 # fi-engine.js:253
    return N((ppf(q) + math.sqrt(rho) * ppf(x)) / math.sqrt(1 - rho))

def exact(n, q, rho, x, m=4000):
    """요인을 m 칸으로 나눠 조건부 이항분포를 섞은 부도 수의 x 분위"""
    F = [-8 + 16 * (i + 0.5) / m for i in range(m)]
    W = [ND.pdf(f) * 16 / m for f in F]
    P = [N((ppf(q) - math.sqrt(rho) * f) / math.sqrt(1 - rho)) for f in F]
    cum = 0.0
    for k in range(n + 1):
        c = math.lgamma(n + 1) - math.lgamma(k + 1) - math.lgamma(n - k + 1)
        cum += sum(w * math.exp(c + k * math.log(p) + (n - k) * math.log1p(-p))
                   for w, p in zip(W, P))
        if cum >= x:
            return k, cum

print("입력            최악 부도율  최악 손실  신용 VaR")
for lab, q, rho, x, R in (
        ("처음 값", .02, .1, .999, .6), ("상관 30%", .02, .3, .999, .6),
        ("신뢰수준 99%", .02, .1, .99, .6), ("회수율 40%", .02, .1, .999, .4),
        ("회수율 0%", .02, .1, .999, 0), ("회수율 80%", .02, .1, .999, .8)):
    w = vasicek(q, rho, x)
    print(f"{lab:9} {w:10.2%} {w * (1 - R) * 100:9.2f} {(w - q) * (1 - R) * 100:9.2f}")
print("종목 수별 99.9% 분위(회수율 60%, 액면 100당 손실)")
for n in (20, 50, 200, 1000):
    k, c = exact(n, .02, .1, .999)
    print(f"{n:5d}종목  부도 {k:3d}개  손실 {k / n * 40:5.2f}  누적확률 {c:.5f}")
