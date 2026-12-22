"""26장 HHI 와 VaR·ES 식을 다시 쓴다. 수익률은 가상 자료."""
import math, random
from statistics import NormalDist, mean, stdev

# (섹터, 등급, 잔존만기, 비중%): 화면의 12종목 예시
HOLD = [("국채", "AAA", 10, 15), ("국채", "AAA", 3, 10),
        ("금융", "AAA", 3, 8), ("금융", "AA", 5, 8),
        ("회사채", "AA", 5, 12), ("회사채", "A", 3, 10),
        ("회사채", "BBB", 2, 7), ("금융", "AA", 2, 6),
        ("유동화", "AAA", 7, 9), ("유동화", "A", 1, 5),
        ("회사채", "AA", 7, 6), ("금융", "A", 2, 4)]

def hhi(w):
    return sum((x / sum(w)) ** 2 for x in w)

def var_es(r, h=10, al=0.99, normal=False):
    k = math.sqrt(h)
    if normal:
        z, m, s = NormalDist().inv_cdf(al), mean(r), stdev(r)
        es = s * k * NormalDist().pdf(z) / (1 - al)
        return -m * h + z * s * k, -m * h + es
    loss = sorted(-x for x in r)
    v = loss[max(0, math.ceil(al * len(loss)) - 1)]
    return v * k, mean(x for x in loss if x >= v) * k

band = lambda t: 0 if t <= 2 else 1 if t <= 5 else 2
KEYS = {"발행사": lambda i, h: i, "섹터": lambda i, h: h[0],
        "등급": lambda i, h: h[1],
        "만기": lambda i, h: band(h[2])}   # 2년, 5년에서 끊음
print("기준    HHI    유효    최대 비중")
for name, key in KEYS.items():
    g = {}
    for i, h in enumerate(HOLD):
        g[key(i, h)] = g.get(key(i, h), 0) + h[3]
    x = hhi(list(g.values()))
    print(f"{name:<4} {x:.3f}  {1 / x:5.1f}개  {max(g.values())}%")

rng = random.Random(3)   # 하루 0.3%, 가끔 1.0% 변동
print("\n10일 99%      역사 VaR/ES     정규 VaR/ES")
for p in (0.0, 0.02, 0.05):
    r = [rng.gauss(0, 0.010 if rng.random() < p else 0.003)
         for _ in range(500)]
    a, b = var_es(r), var_es(r, normal=True)
    print(f"큰 변동 {p:3.0%}   {a[0]:.2%} / {a[1]:.2%}"
          f"   {b[0]:.2%} / {b[1]:.2%}")
