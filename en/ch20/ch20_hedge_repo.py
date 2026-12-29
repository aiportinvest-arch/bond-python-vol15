# ch20_hedge_repo.py - recompute the KTB futures hedge (A34)
# and the repo (A35).
# The portfolio (500 x KRW 100 million, duration 5) and the repo
# (100 x KRW 100 million) are the screens' initial values (hypothetical).
def fut(y, n=3):                          # 5% coupon, paid semiannually
    v = 1 / (1 + y / 2)
    return sum(2.5 * v**k for k in range(1, 2*n + 1)) + 100 * v**(2*n)

def dv01(y, n=3):                # 1 contract (face KRW 100 million), KRW
    return (fut(y - 1e-4, n) - fut(y + 1e-4, n)) / 2 * 1e6

pdv = 500e8 * 5 * 1e-4
print(f"Portfolio DV01 KRW {pdv:,.0f}")
print("Fut  Yield  Theory   1 lot DV01  Contracts")
for n, y in ((3, 5), (5, 5), (10, 5), (3, 3.687), (10, 3.835)):
    d = dv01(y / 100, n)
    print(f"{n:>2}y {y:.3f}%  {fut(y/100, n):.2f}"
          f"  KRW {d:>7,.0f}  {pdv/d:>9.1f}")
print("Residual DV01 (KRW):",
      *(f"{n} contracts {pdv - n*dv01(.05):+,.0f}" for n in (908, 910)),
      sep="  ")

print("\nShort 908 contracts, in KRW hundred million",
      "(Conv: total with convexity)")
print("       Shift         Port    Fut  Total   Conv 30")
for bp in (-100, -50, 50, 100):
    d = bp / 1e4
    f = -(fut(0.05 + d) - 100) / 100 * 908
    print(f"{bp:>+10}bp      {-2500*d:>+7.2f}{f:>+7.2f}{f-2500*d:>+7.2f}"
          f"   {f - 2500*d + 250*30*d*d:>+7.2f}")

mv, cash, rr = 100, 98, 0.031
i30 = cash * rr * 30 / 365
c30 = mv * 0.04 * 30 / 365 - i30
print("\nRepo, amounts in KRW hundred million")
print(f"Interest {i30:.4f}, carry {c30:+.4f},",
      f"break-even rate {4/0.98:.2f}%")
y = 0.03687                               # 3y KTB (2026-11-27)
md = sum(0.5 / (1 + y / 2)**k for k in range(1, 7))
for d in (7, 30, 90, 180):
    c = (mv * y - cash * rr) * d / 365
    print(f"{d:>4} days: carry {c:+.3f},",
          f"a {c/(mv*md)*1e4:.1f}bp yield rise cuts it to 0")
loss = mv * md * 0.005
print(f"Valuation loss on a 50bp rise {loss:.2f};",
      f"against own money of 2 = {loss/2*100:.0f}%")
