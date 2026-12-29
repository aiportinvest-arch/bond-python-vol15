"""Capítulo 36: traslada las fórmulas de la pantalla de inmunización
y prueba casos que la pantalla no muestra. Todas las entradas son
supuestos (pasivo 100, curva plana 4%, dos activos cupón cero)."""
from math import exp
L0 = 100 * exp(-0.04 * 5)          # valor presente del pasivo

def surplus(d1, dL, d2, A1=2, A2=10):
    """Excedente tras choques (pb) a activo corto, pasivo y largo."""
    w = min(1, max(0, (5 - A1) / (A2 - A1)))
    f = lambda d, T: L0 * exp(-d / 1e4 * T)
    asset = (1 - w) * f(d1, A1) + w * f(d2, A2)
    return asset - f(dL, 5), w

w = surplus(0, 0, 0)[1]
print(f"VP del pasivo {L0:.2f}, peso del activo largo {w:.1%}")
for s in (-200, -100, 0, 50, 100, 200):
    print(f"{s:+5d} pb excedente {surplus(s, s, s)[0]:+.4f}")

print("[1] Plazos: peso, duración, varianza, excedente ±100 pb")
for A1, A2 in ((4, 6), (3, 7), (2, 10), (1, 30), (6, 10)):
    up, w = surplus(100, 100, 100, A1, A2)
    dn, _ = surplus(-100, -100, -100, A1, A2)
    m = (1 - w) * A1 + w * A2
    var = (1 - w) * A1**2 + w * A2**2 - m * m
    print(f"{A1} y {A2} años {w:.1%} {m:.2f} {var:.0f}"
          f" {up:+.4f}/{dn:+.4f}")

print("[2] Si la curva se tuerce (choques en pb a 2, 5 y 10 años)")
for d in ((-25, 0, 25), (25, 0, -25), (0, -25, 0)):
    print(d, f"{surplus(*d)[0]:+.4f}")

print("[3] Pesos fijos: pasa el tiempo o se mueven las tasas")
for t, s in ((2, 0), (3, 0), (4, 0), (0, .01), (0, -.01)):
    m1, m2 = max(2 - t, 0), 10 - t   # tras vencer, efectivo
    a, b = 0.625 * exp(-s * m1), 0.375 * exp(-s * m2)
    gap = (a * m1 + b * m2) / (a + b) - (5 - t)
    print(f"Tras {t} años, {s * 1e4:+.0f} pb:", f"{gap:+.3f} años")
