# ch20_hedge_repo.py - Recalcula la cobertura con futuros de bonos
# del Tesoro (A34) y el repo (A35).
# Cartera de 500 y repo de 100 (cientos de millones de KRW), duración
# 5: son los valores iniciales de la pantalla (hipotéticos).
def fut(y, n=3):                     # cupón 5%, pago semestral
    v = 1 / (1 + y / 2)
    return sum(2.5 * v**k for k in range(1, 2*n + 1)) + 100 * v**(2*n)

# KRW por contrato (nominal: 1 en cientos de millones de KRW)
def dv01(y, n=3):
    return (fut(y - 1e-4, n) - fut(y + 1e-4, n)) / 2 * 1e6

pdv = 500e8 * 5 * 1e-4
print(f"DV01 de la cartera: KRW {pdv:,.0f}")
print(f"{'Futuro':<7}{'Rend.':>7}{'Teór.':>8}{'DV01 1 contr.':>15}"
      f"{'Contr.':>10}")
for n, y in ((3, 5), (5, 5), (10, 5), (3, 3.687), (10, 3.835)):
    d = dv01(y / 100, n)
    print(f"{n:>2} años {y:.3f}%  {fut(y/100, n):.2f}"
          f"  KRW {d:>9,.0f}  {pdv/d:>8.1f}")
print("DV01 restante:", ", ".join(
    f"{n} contratos KRW {pdv - n*dv01(.05):+,.0f}"
    for n in (908, 910)))

print("\nVenta de 908 contratos (cientos de millones de KRW)")
print("Conv.: total si la convexidad es 30")
print(f"{'Cambio':>12}{'':6}{'Cart.':>7}{'Fut.':>7}{'Total':>7}"
      f"{'Conv.':>10}")
for bp in (-100, -50, 50, 100):
    d = bp / 1e4
    f = -(fut(0.05 + d) - 100) / 100 * 908
    print(f"{bp:>+10}bp      {-2500*d:>+7.2f}{f:>+7.2f}{f-2500*d:>+7.2f}"
          f"   {f - 2500*d + 250*30*d*d:>+7.2f}")

mv, cash, rr = 100, 98, 0.031
i30 = cash * rr * 30 / 365
c30 = mv * 0.04 * 30 / 365 - i30
print("\nRepo (montos en cientos de millones de KRW)")
print(f"Interés del repo {i30:.4f}, carry {c30:+.4f},",
      f"tasa de equilibrio {4/0.98:.2f}%")
y = 0.03687                # bono del Tesoro a 3 años (2026-11-27)
md = sum(0.5 / (1 + y / 2)**k for k in range(1, 7))
for d in (7, 30, 90, 180):
    c = (mv * y - cash * rr) * d / 365
    print(f"{d:>4} días: carry {c:+.3f},",
          f"si la tasa sube {c/(mv*md)*1e4:.1f} bp queda en 0")
loss = mv * md * 0.005
print(f"Pérdida de valuación si sube 50 bp: {loss:.2f}",
      f"= {loss/2*100:.0f}% del capital propio de 2")
