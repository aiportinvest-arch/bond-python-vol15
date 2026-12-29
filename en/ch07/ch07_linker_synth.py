# Linkers and breakeven inflation (textbook inputs only)
def bond_price(c, y, T, f=2):      # same formula as engine bondP
    n = T * f
    cf = [100 * c / f] * (n - 1) + [100 * c / f + 100]
    return sum(x / (1 + y / f) ** k for k, x in enumerate(cf, 1))

def bei(nom, real):
    return (1 + nom) / (1 + real) - 1

real, nom, inf = 0.012, 0.037, 0.025
rv, be = bond_price(0.01, real, 10), bei(nom, real)
print(f"Real {rv:.3f} nominal {rv * 1.12:.3f} breakeven {be:.3%}")
print(f"Principal adjustment {100 * (1 + inf) ** 10 - 100:.1f}")
for i in (0.01, be, 0.025, 0.04):
    d = (1 + real) * (1 + i) - 1 - nom
    print(f"Inflation {i:.2%}: vs nominal bond "
          f"{round(d * 100, 2) + 0.0:+.2f} pp")
print("If the real yield changes in 1y (inflation 2.5%, 1y hold)")
for r1 in (0.012, 0.016, 0.020):
    end = (bond_price(0.01, r1, 9) + 1) * (1 + inf)
    now = bond_price(0.01, r1, 10)
    print(f"{r1:.1%}: value today {now:.2f}, "
          f"1y return {end / rv - 1:+.2%}")
