# ch16_tranche.py - 1요인 가우스 코풀라로 트랑슈 스프레드를 구한다.
# 교재 예제 입력(이름 125개, 5년, 분기 지급). 실제 상품이 아니다.
from math import comb, exp, pi, sqrt
from statistics import NormalDist
from numpy.polynomial.hermite import hermgauss

ND = NormalDist()
GH = [(x * sqrt(2), w / sqrt(pi)) for x, w in zip(*hermgauss(60))]

def cond_q(Q, rho, F):
    z = (ND.inv_cdf(Q) - sqrt(rho) * F) / sqrt(1 - rho)
    return min(max(ND.cdf(z), 1e-12), 1 - 1e-12)

def tranche(aL, aH, rho, n=125, R=0.4, lam=0.0083, r=0.035):
    nL, nH = aL * n / (1 - R), aH * n / (1 - R)
    left = [min(1, max(0, (nH - k) / (nH - nL)))
            for k in range(n + 1)]        # 부도 k건 뒤 남은 원금
    A = B = C = 0.0
    for F, w in GH:
        prev = 1.0
        for j in range(1, 21):            # 5년 x 분기
            q = cond_q(1 - exp(-lam * j / 4), rho, F)
            e = sum(comb(n, k) * q**k * (1 - q)**(n - k) * left[k]
                    for k in range(n + 1))
            mid = exp(-r * (j - 0.5) / 4)
            A += w * e * exp(-r * j / 4) / 4
            B += w * (prev - e) * mid / 8
            C += w * (prev - e) * mid
            prev = e
    return A, B, C, C / (A + B) * 1e4

RHO = (0.05, 0.15, 0.30, 0.50)
print("층        " + "".join(f"상관{x*100:>3.0f}%  " for x in RHO))
for a, b in ((0, 3), (3, 6), (6, 9), (9, 12), (12, 22)):
    v = [tranche(a / 100, b / 100, x) for x in RHO]
    print(f"{a:>2}~{b:>2}%  " + "".join(f"{x[3]:>8,.1f} " for x in v))
    if a == 3: mz = v

A, B, C, s = mz[1]
dur = (1 - exp(-0.0433 * 5)) / 0.0433     # 화면이 쓰는 풀 듀레이션
print(f"\n3~6%, 상관 15%: A={A:.4f} B={B:.4f} C={C:.4f}")
print(f"100억원 손익(만원): 화면식(x{dur:.3f}), 층 연금(A+B)")
for x, (a, b, _, sp) in zip(RHO, mz):
    p, q = ((s - sp) * d * 100 for d in (dur, a + b))
    print(f"  상관{x*100:>3.0f}%  {p+0:>+8,.0f}  {q+0:>+8,.0f}")
