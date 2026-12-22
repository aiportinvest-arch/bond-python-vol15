# ch19_swap_asw.py - 금리스왑(A29)과 자산스왑(A31)을 다시 구한다.
# 화면 처음 값(고정 4.5%, 평탄 곡선 4%, 5년, 반기, 명목 100).
from math import exp, pi, sqrt
from numpy.polynomial.hermite import hermgauss

GH = [(x * sqrt(2), w / sqrt(pi)) for x, w in zip(*hermgauss(60))]

def ann(r, T=5, f=2):                     # 이자기간 x 할인계수의 합
    return sum(exp(-r * k / f) / f for k in range(1, int(T * f) + 1))

def pv(K, r, T=5):                        # 고정 지급자 가치
    return 100 * (1 - exp(-r * T) - K * ann(r, T))

K, r = 0.045, 0.04
fix, flt = 100 * K * ann(r), 100 * (1 - exp(-5 * r))
dv = (pv(K, r + 1e-4) - pv(K, r - 1e-4)) / 2
print(f"변동 {flt:.3f} - 고정 {fix:.3f} = {pv(K, r):.4f}")
print("균형 금리 연 1·2·4회:",
      *(f"{(1-exp(-5*r))/ann(r, 5, f)*100:.3f}%" for f in (1, 2, 4)))
print(f"DV01 {dv:.4f}, 곡선 5%면 {pv(K, 0.05):+.3f}")
print(f"이자기간 1/2 을 빼먹으면 {flt - 2*fix:.2f}")

print("\n시점  기대 노출  95% 노출 (금리 변동성 연 100bp)")
for t in range(1, 5):
    sd = 0.01 * sqrt(t)
    ee = sum(w * max(pv(K, r + sd * z, 5 - t), 0) for z, w in GH)
    print(f" {t}년   {ee:>6.3f}    {pv(K, r + 1.645*sd, 5 - t):>6.3f}")

need = 5 / dv                             # 채권 100, 듀레이션 5
print(f"\n헤지 명목 {need:.0f}")
for d in (-0.01, 0.01):
    bond = -500 * d + 1500 * d * d        # 볼록성 30
    sw = (pv(K, r + d) - pv(K, r)) * need / 100
    print(f"{d*1e4:+.0f}bp: 채권 {bond:+.2f} 스왑 {sw:+.2f} 합 {bond+sw:+.2f}")

A = ann(r, 5, 1)
ps = 5 * A + 100 * exp(-5 * r)            # 쿠폰 5% 채권
print(f"\n스왑 곡선 가격 {ps:.3f}")
print("시가   자산스왑 a  a - CDS 50bp  화면의 '연 수익'")
for p in (95, 100, 102.5, 105, 110):
    a = (ps - p) / A * 100
    scr = f"{50 - a:.1f}bp" if a < 50 else "-"
    print(f"{p:>5.1f} {a:>8.1f}bp   {a - 50:>+7.1f}bp    {scr:>8}")
