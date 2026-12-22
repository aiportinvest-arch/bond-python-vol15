# 신주인수권부사채: 희석한 워런트 + 채권(교재 입력만 쓴다)
from math import exp, log, sqrt
from statistics import NormalDist
N = NormalDist().cdf

def bs_call(S, K=55, T=3, r=0.03, s=0.30):   # 엔진 bsCall
    d1 = (log(S / K) + (r + s * s / 2) * T) / (s * sqrt(T))
    return S * N(d1) - K * exp(-r * T) * N(d1 - s * sqrt(T))

def bond(y):                       # 쿠폰 2%, 3년, 연 1회
    return 2 / (1 + y) + 2 / (1 + y) ** 2 + 102 / (1 + y) ** 3

n, m, K = 100, 20, 55              # 기존 주식·워런트(만 주), 행사가
call, dil = bs_call(50), n / (n + m)
w = dil * call
print(f"콜 {call:.3f} × {dil:.4f} = 워런트 {w:.3f}")
print(f"채권 {bond(0.04):.2f} 합계 {bond(0.04) + w:.2f}",
      f"(무위험 3%로만 할인하면 채권 {bond(0.03):.2f})")
print(f"만기 손익분기 주가 {K + w / dil:.1f}")
for s in (75, 100):
    after = (n * s + m * K) / (n + m)
    print(f"만기 {s}: 행사 뒤 주가 {after:.2f}, 지급 {after - K:.2f},"
          f" 식 {dil * (s - K):.2f}")
print("워런트 수: 계수만 곱한 값 / 워런트 몫까지 되풀이해 푼 값")
for m2 in (0, 20, 50, 100):
    f = x = n / (n + m2) * call
    for _ in range(200):
        x = n / (n + m2) * bs_call(50 + m2 / n * x)
    print(f"  {m2}만 주: {f:.2f} / {x:.2f}")
