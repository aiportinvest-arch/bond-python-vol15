# Bono con warrants (BW): warrant diluido + bono
# (solo usa los datos del libro)
from math import exp, log, sqrt
from statistics import NormalDist
N = NormalDist().cdf

def bs_call(S, K=55, T=3, r=0.03, s=0.30):   # bsCall del motor
    d1 = (log(S / K) + (r + s * s / 2) * T) / (s * sqrt(T))
    return S * N(d1) - K * exp(-r * T) * N(d1 - s * sqrt(T))

def bond(y):                       # cupón 2%, 3 años, pago anual
    return 2 / (1 + y) + 2 / (1 + y) ** 2 + 102 / (1 + y) ** 3

# acciones y warrants (en decenas de miles), precio de ejercicio
n, m, K = 100, 20, 55
call, dil = bs_call(50), n / (n + m)
w = dil * call
print(f"Call {call:.3f} × {dil:.4f} = warrant {w:.3f}")
print(f"Bono {bond(0.04):.2f} total {bond(0.04) + w:.2f}",
      f"(bono descontado solo al 3% sin riesgo: {bond(0.03):.2f})")
print("Precio de la acción de equilibrio al vencimiento",
      f"{K + w / dil:.1f}")
for s in (75, 100):
    after = (n * s + m * K) / (n + m)
    print(f"Vencimiento {s}: acción tras ejercicio {after:.2f},"
          f" pago {after - K:.2f}, fórmula {dil * (s - K):.2f}")
print("Número de warrants (en decenas de miles de acciones):")
print("solo con el factor / iterando con el valor del warrant")
for m2 in (0, 20, 50, 100):
    f = x = n / (n + m2) * call
    for _ in range(200):
        x = n / (n + m2) * bs_call(50 + m2 / n * x)
    print(f"  {m2}: {f:.2f} / {x:.2f}")
