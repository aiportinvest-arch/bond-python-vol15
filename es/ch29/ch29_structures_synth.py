"""Capítulo 29. Construye la escalera, el barbell y el bullet de manual
con bonos ficticios a la par."""
import math

def price(c, y, T):   # cupón anual, valor nominal 1
    return sum((c + (k == T)) / (1 + y) ** k
               for k in range(1, T + 1))

def risk(y, T):       # duración modificada, convexidad
    pv = [(k, (y + (k == T)) / (1 + y) ** k)
          for k in range(1, T + 1)]
    return (sum(k * p for k, p in pv) / (1 + y),
            sum(k * (k + 1) * p for k, p in pv) / (1 + y) ** 2)

def compare(N, slope, tgt=3.0):
    ys = [0.035 + slope * math.log10(T) for T in range(1, N + 1)]
    ds, cs = zip(*(risk(y, T) for T, y in enumerate(ys, 1)))
    near = min(range(N), key=lambda i: abs(ds[i] - tgt))
    wl = (tgt - ds[0]) / (ds[-1] - ds[0])
    W = {"Escalera": [1 / N] * N,
         "Barbell": [1 - wl] + [0] * (N - 2) + [wl],
         "Bullet": [float(i == near) for i in range(N)]}
    pl = {}
    for k, w in W.items():
        mix = lambda xs: sum(a * b for a, b in zip(w, xs))
        pl[k] = [mix([price(y, y + s, T) - 1
                      for T, y in enumerate(ys, 1)])
                 for s in (0.01, 0.02, -0.02)]
        print(f"{k:<10} {mix(ys):.2%}  {mix(ds):.2f}  {mix(cs):5.1f}"
              f"  {pl[k][0]:+.2%}")
    adv = (sum(pl["Barbell"][1:]) - sum(pl["Bullet"][1:])) * 50
    print(f"Peso largo del barbell {wl:.0%}, "
          f"ventaja media con ±200 pb {adv:+.2f} pp")

print("Estructura Rend.  Dur.  Conv.  +100 pb")
compare(5, 0.01)
print("Con plazo máximo de 10 años")
compare(10, 0.01)
