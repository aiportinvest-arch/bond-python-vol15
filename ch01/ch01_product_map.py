# 1장: 상품 지도(B01)의 미니 계산(가상 조건)
from math import exp

def bond(c, y, T, f=2):  # 국채: (가격, 수정 듀레이션)
    pv = [100 * (c / f + (k == T * f)) / (1 + y / f) ** k
          for k in range(1, T * f + 1)]
    P, W = sum(pv), sum(k / f * a for k, a in enumerate(pv, 1))
    return P, W / P / (1 + y / f)

def corp(y, lam, c=5, R=40, T=5):  # 원금 + 쿠폰 + 회수
    p = 100 * exp(-(lam + y) * T)
    for t in range(1, T + 1):
        S, S0 = exp(-lam * t), exp(-lam * (t - 1))
        p += c * S * exp(-y * t) + R * (S0 - S) * exp(-y * (t - .5))
    return p

def frn(y, margin=.01, dm=.01, n=8, f=4):
    return sum(((y + margin) / f * 100 + 100 * (k == n))
               / (1 + (y + dm) / f) ** k
               for k in range(1, n + 1))

def mbs(y, cpr=.06, n=360, r=.06 / 12):  # 조기상환 고정
    smm, b, pv = 1 - (1 - cpr) ** (1 / 12), 100.0, 0.0
    for k in range(1, n + 1):
        i = b * r; s = i / (1 - (1 + r) ** (k - n - 1)) - i
        prin = s + (b - s) * smm
        pv += (i + prin) / (1 + y / 12) ** k; b -= prin
    return pv

def irs(y, K=.045, T=5, f=2):  # 고정 4.5% 지급, 원금 100
    return 100 * (1 - exp(-y * T)) - 100 * K / f * sum(
        exp(-y * k / f) for k in range(1, T * f + 1))

def prices(y=.04, lam=.02):
    return {"gov": bond(.04, y, 5)[0], "corp": corp(y, lam),
            "frn": frn(y), "elb": 1000 * exp(-3 * y),
            "mbs": mbs(y), "irs": irs(y)}

NAME = dict(gov="국채", corp="회사채", frn="변동금리채",
            elb="ELB 채권 부분", mbs="MBS",
            irs="스왑 고정 지급")
if __name__ == "__main__":
    a, b, c = prices(), prices(y=.05), prices(lam=.04)
    print("   처음 값   금리 5%  위험률 4%")
    for k in a:
        print(*(f"{x[k]:>9.3f}" for x in (a, b, c)), NAME[k])
    print(f"국채 듀레이션 {bond(.04, .04, 5)[1]:.3f}년")
    print(f"회사채, 부도가 없다면 {corp(.04, 0):.2f}")
