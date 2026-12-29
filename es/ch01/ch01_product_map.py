# Cap. 1: minicálculo del mapa de productos (B01), datos supuestos
from math import exp

def bond(c, y, T, f=2):  # Tesoro: (precio, duración modificada)
    pv = [100 * (c / f + (k == T * f)) / (1 + y / f) ** k
          for k in range(1, T * f + 1)]
    P, W = sum(pv), sum(k / f * a for k, a in enumerate(pv, 1))
    return P, W / P / (1 + y / f)

def corp(y, lam, c=5, R=40, T=5):  # principal + cupón + recuperación
    p = 100 * exp(-(lam + y) * T)
    for t in range(1, T + 1):
        S, S0 = exp(-lam * t), exp(-lam * (t - 1))
        p += c * S * exp(-y * t) + R * (S0 - S) * exp(-y * (t - .5))
    return p

def frn(y, margin=.01, dm=.01, n=8, f=4):
    return sum(((y + margin) / f * 100 + 100 * (k == n))
               / (1 + (y + dm) / f) ** k
               for k in range(1, n + 1))

def mbs(y, cpr=.06, n=360, r=.06 / 12):  # prepago constante
    smm, b, pv = 1 - (1 - cpr) ** (1 / 12), 100.0, 0.0
    for k in range(1, n + 1):
        i = b * r; s = i / (1 - (1 + r) ** (k - n - 1)) - i
        prin = s + (b - s) * smm
        pv += (i + prin) / (1 + y / 12) ** k; b -= prin
    return pv

def irs(y, K=.045, T=5, f=2):  # paga fijo 4.5%, nocional 100
    return 100 * (1 - exp(-y * T)) - 100 * K / f * sum(
        exp(-y * k / f) for k in range(1, T * f + 1))

def prices(y=.04, lam=.02):
    return {"gov": bond(.04, y, 5)[0], "corp": corp(y, lam),
            "frn": frn(y), "elb": 1000 * exp(-3 * y),
            "mbs": mbs(y), "irs": irs(y)}

NAME = dict(gov="Bono del Tesoro", corp="Bono corporativo",
            frn="Bono de tasa flotante",
            elb="ELB, parte de bono", mbs="MBS",
            irs="Swap, paga fijo")
if __name__ == "__main__":
    a, b, c = prices(), prices(y=.05), prices(lam=.04)
    print("  Inicial   Tasa 5% Riesgo 4%")
    for k in a:
        print(*(f"{x[k]:>9.3f}" for x in (a, b, c)), NAME[k])
    print(f"Duración del Tesoro: {bond(.04, .04, 5)[1]:.3f} años")
    print(f"Bono corporativo sin impago: {corp(.04, 0):.2f}")
