# ch18_cln_nth.py - CLN(A21), n번째 부도 CDS(A28), 크레딧 스왑션(A32)
# 화면 처음 값(교재 예제와 가상 값)이며 실제 상품이 아니다.
from math import comb, exp, log, pi, sqrt
from statistics import NormalDist
from numpy.polynomial.hermite import hermgauss

ND = NormalDist()
GH = [(x * sqrt(2), w / sqrt(pi)) for x, w in zip(*hermgauss(60))]
lam, R, r, YR = 0.02, 0.4, 0.05, range(1, 6)
mid = lambda j: exp(-r * (j - 0.5))

def nth(k, n, rho):                       # fi-engine.js nthToDefault
    pay = acc = prot = 0.0
    for F, w in GH:
        P = [0.0]                         # j년까지 k건 이상 부도
        for j in YR:
            z = ND.inv_cdf(1 - exp(-lam * j)) - sqrt(rho) * F
            q = ND.cdf(z / sqrt(1 - rho))
            P.append(1 - sum(comb(n, i) * q**i * (1 - q)**(n - i)
                             for i in range(k)))
            dP = P[j] - P[j - 1]
            pay += w * (1 - P[j]) * exp(-r * j)
            acc += w * dP * mid(j) / 2
            prot += w * (1 - R) * dP * mid(j)
    return pay, prot, prot / (pay + acc) * 1e4

fs = nth(1, 1, 0.3)[2] / 1e4              # 이름 하나 = 보통 CDS
cp = 100 * (exp(r) - 1 + fs)
a = sum(cp * exp(-(lam + r) * j) for j in YR)
b = 100 * exp(-(lam + r) * 5)
c = sum(100 * R * (exp(-lam * (j - 1)) - exp(-lam * j)) * mid(j)
        for j in YR)
print(f"CLN 쿠폰 {cp:.2f}% (공정 CDS {fs*1e4:.1f}bp)")
print(f"  쿠폰 {a:.3f} + 원금 {b:.3f} + 회수 {c:.3f} = {a+b+c:.3f}")

print("순번  상관10%  상관30%  상관50%   지급PV  보장PV(30%)")
for k in range(1, 6):
    x, y, z = (nth(k, 10, q) for q in (0.1, 0.3, 0.5))
    print(f"{k:>3} {x[2]:>9.1f}{y[2]:>9.1f}{z[2]:>9.1f}"
          f"   {y[0]:.4f}  {y[1]:.4f}")

F, K, v, A = 0.012, 0.010, 0.5, 4.1       # 1년 만기 블랙 식
d1 = log(F / K) / v + v / 2; d2 = d1 - v
pay = A * (F * ND.cdf(d1) - K * ND.cdf(d2)) * 1e4
rec = A * (K * ND.cdf(-d2) - F * ND.cdf(-d1)) * 1e4
print(f"스왑션 {pay:.2f} - {rec:.2f} = {pay-rec:.2f},",
      f"연금 x (F-K) = {A*(F-K)*1e4:.2f}, N(d2) {ND.cdf(d2)*100:.1f}%")
