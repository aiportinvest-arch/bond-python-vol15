# ch14_elb_synth.py — Reescribe en Python la fórmula de A20 (capital
# garantizado) y le agrega el crédito del emisor y la comisión.
# Las entradas son el ejemplo del libro y supuestos ilustrativos.
import math
from statistics import NormalDist

N = NormalDist().cdf

def call(s, k, t, r, vol):           # fi-engine.js:111
    d1 = ((math.log(s / k) + (r + vol * vol / 2) * t)
          / (vol * math.sqrt(t)))
    return (s * N(d1)
            - k * math.exp(-r * t) * N(d1 - vol * math.sqrt(t)))

def calc(r=0.06, vol=0.20, t=3, k=100, n=1000, sp=0.0, fee=0.0):
    z = n * math.exp(-(r + sp) * t)  # sp = spread del emisor
    bud = n * (1 - fee) - z
    c = call(100, k, t, r, vol) / 100 * n
    return z, bud, c, bud / c

def payoff(idx, part, n=1000, k=100):
    return n + part * n * max(idx - k, 0) / 100

if __name__ == "__main__":
    z, bud, c, p = calc()
    print(f"[1] Bono cupón cero {z:.2f}  Presupuesto {bud:.2f}"
          f"  Call {c / 10:.2f}  Participación {p:.1%}\n"
          f"    Reembolso con índice 120: {payoff(120, p):,.1f}")
    kr = math.exp(0.18) - 1
    print(f"[2] Interés sacrificado (al vencimiento) {1000 * kr:.1f},"
          f" índice de equilibrio {100 + 100 * kr / p:.1f}%")
    rs = (0.02, 0.03, 0.04, 0.06, 0.08)
    print("[3] Participación: columnas = tasa, filas = volatilidad")
    print("         " + "".join(f"{r:8.0%}" for r in rs))
    for vol in (0.10, 0.20, 0.40, 0.60):
        print(f"    {vol:4.0%} " + "".join(
            f"{calc(r, vol)[3]:8.1%}" for r in rs))
    print("[4] Strike / participación / reembolso con índice"
          " 100, 120 y 150")
    for k in (80, 100, 120):
        p = calc(k=k)[3]
        print(f"    {k:3d}  {p:6.1%}" + "".join(
            f"  {payoff(i, p, k=k):7,.1f}" for i in (100, 120, 150)))
    print("[5] Participación por plazo:", "  ".join(
        f"{t} {'año' if t == 1 else 'años'} {calc(t=t)[3]:.1%}"
        for t in (1, 2, 3, 5)))
    print("[6] Spread del emisor / comisión / participación /"
          " prob. de impago a 3 años")
    for sp in (0, 0.01, 0.02):       # recuperación de 40% (cap. 5)
        pd = 1 - math.exp(-sp / 0.6 * 3)
        for fee in (0, 0.02):
            print(f"    {sp * 1e4:3.0f}bp  {fee:.0%}"
                  f"  {calc(sp=sp, fee=fee)[3]:.1%}  {pd:.1%}")
