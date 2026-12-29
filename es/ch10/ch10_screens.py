# Ejecuta las pantallas BW (A11) y EB (A12); componente de crédito
# y probabilidad de canje del EB (bono canjeable)
from math import exp, sqrt
from ch10_host import load, screen

def eb(S=50, lam=0.01, n=12, vol=0.3, r=0.05, T=0.75):
    dt = T / n         # malla del cap. 9 (razón de canje 2, call 113)
    u, a, e = exp(vol * sqrt(dt)), exp(r * dt), exp(-lam * dt)
    d = 1 / u
    pu, pd = (a - d * e) / (u - d), (u * e - a) / (u - d)
    V = [max(2 * S * u ** (2 * j - n), 100) for j in range(n + 1)]
    P = [float(v > 100 + 1e-9) for v in V]   # ¿canje al vencimiento?
    for i in range(n - 1, -1, -1):
        for j in range(i + 1):
            c = pu * V[j + 1] + pd * V[j] + (1 - e) * 40
            V[j] = max(2 * S * u ** (2 * j - i),
                       min(113, c * exp(-r * dt)))
            P[j] = pu * P[j + 1] + pd * P[j]
    return V[0], P[0]

for sid, name, o in [
        ("A11", "valores iniciales", {}),
        ("A11", "no separable", {"sp": "non"}),
        ("A11", "warrant a 5 años", {"T": 5}),
        ("A12", "valores iniciales", {}),
        ("A12", "tasa de impago 5%", {"lam": 5})]:
    k = screen(sid, **o)[0]
    print(sid, name + ":", *(f"{a}={b}" for a, b in k.items()))
print(f"EB en Python {eb()[0]:.3f},",
      f"emisor sin riesgo {eb(lam=0)[0]:.3f},",
      f"3 pasos {eb(n=3)[0]:.3f}")
print("Probabilidad de canje:",
      *(f"{n} pasos {eb(n=n)[1]:.1%}" for n in (12, 201)))
for s in (30, 50, 70):
    print(f"Acción {s}, tasa de impago 0/5/10%:",
          *(f"{eb(s, x)[0]:.2f}" for x in (0, 0.05, 0.10)))
print("Número de emisiones", load("fi_market_map")["mezz"])
