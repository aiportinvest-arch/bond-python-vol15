# Capítulo 5: separa en tres partes la fórmula de precio de la
# pantalla de bonos corporativos (A04).
from math import exp

def price(lam, R=.4, r=.05, T=5, c=5.0):  # (cupón, recup., principal)
    cpn = rec = 0.0
    for t in range(1, T + 1):
        S, S0 = exp(-lam * t), exp(-lam * (t - 1))
        cpn += c * S * exp(-r * t)
        rec += R * 100 * (S0 - S) * exp(-r * (t - .5))
    return cpn, rec, 100 * exp(-(lam + r) * T)

def P(lam, **kw): return sum(price(lam, **kw))

def z_of(p):  # z que da el mismo precio al descontar a r + z (pb)
    a, b = -.05, 1.0
    for _ in range(60):
        m = (a + b) / 2
        a, b = (m, b) if P(0, r=.05 + m) > p else (a, m)
    return a * 1e4

if __name__ == "__main__":
    a, b, d = price(.02); p = a + b + d
    print(f"Cupón {a:.3f} + recuperación {b:.3f}"
          f" + principal {d:.3f} = {p:.3f}")
    print(f"Libre de riesgo {P(0):.3f}, diferencia {P(0) - p:.3f}")
    print("\nChoque del diferencial")
    print("    Choque     Precio   Cambio")
    for ds in (-100, 100, 200, 300):
        q = P(.02 + ds / 6000)
        print(f"{ds:>+8}pb{q:>11.3f}{q / p - 1:>+9.2%}")
    print("\nRecup    Difer.    Precio   +100 pb")
    for R in (0, .2, .4, .6):
        q = P(.02, R=R); g = P(.02 + .01 / (1 - R), R=R) / q - 1
        print(f"{R:>5.0%}{200 * (1 - R):>8.0f}pb{q:>10.3f}{g:>+10.2%}")
    print("\n Tasa  Sup. 5a  Aprox.(pb)   Despeje(pb)     Precio")
    for lam in (.005, .02, .05, .10):
        q, S = P(lam), exp(-5 * lam)
        print(f"{lam:>5.1%}{S:>9.1%}{lam * 6000:>12.0f}"
              f"{z_of(q):>14.1f}{q:>11.3f}")
