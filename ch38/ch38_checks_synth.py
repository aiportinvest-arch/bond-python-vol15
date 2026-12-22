"""38장: CDS 시험을 엔진 없이 계산하고 일부러 틀려 본다."""
from math import exp

def cds(lam, R=0.4, r=0.05, accrual=True):
    """공정 스프레드 bp. 부도는 해의 한가운데(17장)."""
    pay = prot = 0
    for j in range(1, 6):
        q = exp(-lam * (j - 1)) - exp(-lam * j)
        d = exp(-r * (j - 0.5))
        pay += exp(-(lam + r) * j) + accrual * 0.5 * q * d
        prot += (1 - R) * q * d
    return prot / pay * 1e4

def check(i, got, want, tol):
    ok = "통과" if abs(got - want) <= tol else "불일치"
    print(f"{i} {got:.4f} 정답 {want} 허용 {tol} {ok}")

def mono(i, ys):
    ok = all(b > a for a, b in zip(ys, ys[1:]))
    print(i, *(f"{y:.1f}" for y in ys),
          "통과" if ok else "불일치")

L = (.005, .01, .02, .04)
print("맞는 식")
check("T11", cds(0.02), 123, 0.5)
mono("M01", [cds(x) for x in L])
print("경과 프리미엄을 빠뜨린 식")
check("T11", cds(0.02, accrual=False), 123, 0.5)
mono("M01", [cds(x, accrual=False) for x in L])
