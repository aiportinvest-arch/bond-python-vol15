# Bono indexado e inflación de equilibrio (solo datos del libro)
def bond_price(c, y, T, f=2):      # misma fórmula que bondP del motor
    n = T * f
    cf = [100 * c / f] * (n - 1) + [100 * c / f + 100]
    return sum(x / (1 + y / f) ** k for k, x in enumerate(cf, 1))

def bei(nom, real):
    return (1 + nom) / (1 + real) - 1

real, nom, inf = 0.012, 0.037, 0.025
rv, be = bond_price(0.01, real, 10), bei(nom, real)
print(f"Real {rv:.3f} nominal {rv * 1.12:.3f} equilibrio {be:.3%}")
print(f"Ajuste del principal {100 * (1 + inf) ** 10 - 100:.1f}")
for i in (0.01, be, 0.025, 0.04):
    d = (1 + real) * (1 + i) - 1 - nom
    print(f"Inflación {i:.2%}: frente al bono nominal "
          f"{round(d * 100, 2) + 0.0:+.2f} pp")
print("Si el rendimiento real cambia en 1 año "
      "(inflación 2.5%, tenencia de 1 año)")
for r1 in (0.012, 0.016, 0.020):
    end = (bond_price(0.01, r1, 9) + 1) * (1 + inf)
    now = bond_price(0.01, r1, 10)
    print(f"{r1:.1%}: valor hoy {now:.2f}, "
          f"rendimiento a 1 año {end / rv - 1:+.2%}")
