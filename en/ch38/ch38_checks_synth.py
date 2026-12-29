"""Ch. 38: compute the CDS tests without the engine, then break one."""
from math import exp

def cds(lam, R=0.4, r=0.05, accrual=True):
    """Fair spread in bp. Default falls mid-year (Chapter 17)."""
    pay = prot = 0
    for j in range(1, 6):
        q = exp(-lam * (j - 1)) - exp(-lam * j)
        d = exp(-r * (j - 0.5))
        pay += exp(-(lam + r) * j) + accrual * 0.5 * q * d
        prot += (1 - R) * q * d
    return prot / pay * 1e4

def check(i, got, want, tol):
    ok = "pass" if abs(got - want) <= tol else "mismatch"
    print(f"{i} {got:.4f} expected {want} tol {tol} {ok}")

def mono(i, ys):
    ok = all(b > a for a, b in zip(ys, ys[1:]))
    print(i, *(f"{y:.1f}" for y in ys),
          "pass" if ok else "mismatch")

L = (.005, .01, .02, .04)
print("Correct formula")
check("T11", cds(0.02), 123, 0.5)
mono("M01", [cds(x) for x in L])
print("Formula without the accrued premium")
check("T11", cds(0.02, accrual=False), 123, 0.5)
mono("M01", [cds(x, accrual=False) for x in L])
