# ch19_swap_asw.py - Recalcula el swap de tasas (A29) y el asset swap
# (A31). Valores iniciales de la pantalla (fija 4.5%, curva plana 4%,
# 5 años, semestral, nocional 100).
from math import exp, pi, sqrt
from numpy.polynomial.hermite import hermgauss

GH = [(x * sqrt(2), w / sqrt(pi)) for x, w in zip(*hermgauss(60))]

def ann(r, T=5, f=2):          # suma de período x factor de descuento
    return sum(exp(-r * k / f) / f for k in range(1, int(T * f) + 1))

def pv(K, r, T=5):                        # valor para quien paga fija
    return 100 * (1 - exp(-r * T) - K * ann(r, T))

K, r = 0.045, 0.04
fix, flt = 100 * K * ann(r), 100 * (1 - exp(-5 * r))
dv = (pv(K, r + 1e-4) - pv(K, r - 1e-4)) / 2
print(f"Variable {flt:.3f} - fija {fix:.3f} = {pv(K, r):.4f}")
print("Tasa de equilibrio con 1, 2 y 4 pagos al año:",
      *(f"{(1-exp(-5*r))/ann(r, 5, f)*100:.3f}%" for f in (1, 2, 4)))
print(f"DV01 {dv:.4f}, con la curva en 5%: {pv(K, 0.05):+.3f}")
print(f"Si se omite el período de 1/2: {flt - 2*fix:.2f}")

print("\nAños  Exp. esperada  Exp. 95%  (vol. de tasas: 100bp anual)")
for t in range(1, 5):
    sd = 0.01 * sqrt(t)
    ee = sum(w * max(pv(K, r + sd * z, 5 - t), 0) for z, w in GH)
    print(f"{t:>4}  {ee:>13.3f}  {pv(K, r + 1.645*sd, 5 - t):>8.3f}")

need = 5 / dv                             # bono 100, duración 5
print(f"\nNocional de cobertura {need:.0f}")
for d in (-0.01, 0.01):
    bond = -500 * d + 1500 * d * d        # convexidad 30
    sw = (pv(K, r + d) - pv(K, r)) * need / 100
    print(f"{d*1e4:+.0f}bp: bono {bond:+.2f} swap {sw:+.2f} "
          f"total {bond+sw:+.2f}")

A = ann(r, 5, 1)
ps = 5 * A + 100 * exp(-5 * r)            # bono con cupón de 5%
print(f"\nPrecio con la curva swap {ps:.3f}")
print("Precio   ASW (a)  a-CDS 50bp  'Gan./año' (pantalla)")
for p in (95, 100, 102.5, 105, 110):
    a = (ps - p) / A * 100
    scr = f"{50 - a:.1f}bp" if a < 50 else "-"
    print(f"{p:>5.1f} {a:>8.1f}bp   {a - 50:>+7.1f}bp    {scr:>8}")
