# ch11_rcps_synth.py — A13(RCPS) 식을 파이썬으로 다시 쓰고, 화면이
# 뺀 주가 변동성을 넣어 본다. 입력은 모두 설명용 가정이다.
import math
from statistics import NormalDist

N = NormalDist().cdf
# 투자금(억원)·상환(%)·년·전환비율·주가(만원)·할인율
INV, RP, T, CR, S, DR = 100.0, 130.0, 3, 10.0, 12.0, 0.08

def conv(s):
    return INV * CR * s / 100

def pay(s, red=True):
    return max(INV * RP / 100, conv(s)) if red else conv(s)

def irr(cfs, lo=-0.95, hi=5.0):     # 이분법
    f = lambda r: sum(c / (1 + r) ** i for i, c in enumerate(cfs))
    for _ in range(200):
        m = (lo + hi) / 2
        lo, hi = (m, hi) if f(lo) * f(m) > 0 else (lo, m)
    return (lo + hi) / 2

def irr_of(s, red=True, t=T):
    return irr([-INV] + [0] * (t - 1) + [pay(s, red)])

df = (1 + DR) ** -T
print(f"[1] 상환 {INV * RP / 100 * df:.2f}  전환 {conv(S) * df:.2f}"
      f"  IRR {irr_of(S):.4%}  경계 {RP / CR:.1f}")
print(f"[2] 상환권 끔: 주가 12 {irr_of(S, False):.2%},"
      f" 주가 6 {irr_of(6, False):.2%}")
print("[3] 상환 시점 / 130%의 IRR / 9.14%에 필요한 상환 금액")
for t in (1, 3, 5, 7):
    print(f"    {t}년  {irr_of(S, t=t):7.2%}"
          f"  {100 * (1 + irr_of(S)) ** t:6.1f}%")

def call(s0, k, t, r, vol):         # 블랙-숄즈 콜과 행사 확률
    d2 = ((math.log(s0 / k) + (r - vol * vol / 2) * t)
          / (vol * math.sqrt(t)))
    c = (s0 * N(d2 + vol * math.sqrt(t))
         - k * math.exp(-r * t) * N(d2))
    return c, N(d2)

# max(130, 10S) = 130 + 10·max(S - 13, 0): 상환금 + 콜 10주
# 3년 뒤 주가의 평균이 12 가 되도록 오늘 주가를 S·df 로 둔다
print("[4] 변동성  상환금   콜    합계  전환확률  상환권의 값")
for vol in (0.001, 0.2, 0.4, 0.8):
    c, p = call(S * df, RP / CR, T, math.log(1 + DR), vol)
    c *= CR * INV / 100
    v = INV * RP / 100 * df + c
    print(f"    {vol:5.1%} {v - c:7.2f} {c:6.2f} {v:7.2f}"
          f"  {p:6.1%}  {v - conv(S) * df:7.2f}")
