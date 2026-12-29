# ch11_rcps_synth.py — reescribe en Python las fórmulas de A13 (RCPS)
# y agrega la volatilidad de la acción, que la pantalla omite.
# Todas las entradas son supuestos ilustrativos.
import math
from statistics import NormalDist

N = NormalDist().cdf
# inversión (cientos de millones de KRW), rescate (%), años, razón de
# conversión, precio de la acción (10 mil KRW), tasa de descuento
INV, RP, T, CR, S, DR = 100.0, 130.0, 3, 10.0, 12.0, 0.08

def conv(s):
    return INV * CR * s / 100

def pay(s, red=True):
    return max(INV * RP / 100, conv(s)) if red else conv(s)

def irr(cfs, lo=-0.95, hi=5.0):     # bisección
    f = lambda r: sum(c / (1 + r) ** i for i, c in enumerate(cfs))
    for _ in range(200):
        m = (lo + hi) / 2
        lo, hi = (m, hi) if f(lo) * f(m) > 0 else (lo, m)
    return (lo + hi) / 2

def irr_of(s, red=True, t=T):
    return irr([-INV] + [0] * (t - 1) + [pay(s, red)])

df = (1 + DR) ** -T
print(f"[1] Rescate {INV * RP / 100 * df:.2f}"
      f"  Conversión {conv(S) * df:.2f}"
      f"  TIR {irr_of(S):.4%}  Frontera {RP / CR:.1f}")
print(f"[2] Sin derecho de rescate: acción 12 {irr_of(S, False):.2%},"
      f" acción 6 {irr_of(6, False):.2%}")
print("[3] Año de rescate / TIR con 130% / rescate para lograr 9.14%")
for t in (1, 3, 5, 7):
    print(f"    año {t}  {irr_of(S, t=t):7.2%}"
          f"  {100 * (1 + irr_of(S)) ** t:6.1f}%")

def call(s0, k, t, r, vol):  # call Black-Scholes y prob. de ejercicio
    d2 = ((math.log(s0 / k) + (r - vol * vol / 2) * t)
          / (vol * math.sqrt(t)))
    c = (s0 * N(d2 + vol * math.sqrt(t))
         - k * math.exp(-r * t) * N(d2))
    return c, N(d2)

# max(130, 10S) = 130 + 10·max(S - 13, 0): rescate + 10 calls
# El precio de hoy es S·df para que la media a 3 años sea 12
# P.conv = probabilidad de conversión; derecho = valor del derecho
# de rescate
print("[4]  vol. rescate   call   total  P.conv  derecho")
for vol in (0.001, 0.2, 0.4, 0.8):
    c, p = call(S * df, RP / CR, T, math.log(1 + DR), vol)
    c *= CR * INV / 100
    v = INV * RP / 100 * df + c
    print(f"    {vol:5.1%} {v - c:7.2f} {c:6.2f} {v:7.2f}"
          f"  {p:6.1%}  {v - conv(S) * df:7.2f}")
