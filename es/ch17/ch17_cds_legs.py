# ch17_cds_legs.py - Despliega por año las dos patas de un CDS y
# obtiene el spread.
# Datos del ejemplo del libro (tasa de riesgo 2%, recuperación 40%,
# interés 5%, 5 años).
from math import exp

def legs(lam, R, r, T=5, f=1):
    S, rows = lambda t: exp(-lam * t), []
    for j in range(1, round(T * f) + 1):
        t, dp = j / f, S((j - 1) / f) - S(j / f)
        mid = exp(-r * (j - 0.5) / f)     # descuento a mitad del periodo
        rows.append((t, S(t), S(t) * exp(-r * t) / f,
                     0.5 * dp * mid / f, (1 - R) * dp * mid))
    return rows

def total(rows):                          # VP de pagos, VP de protección
    return sum(q[2] + q[3] for q in rows), sum(q[4] for q in rows)

def bp(*a):
    d, p = total(legs(*a)); return p / d * 1e4

def implied(s, R, r=0.05, T=5):           # inversión por bisección
    lo, hi = 1e-9, 2.0
    for _ in range(80):
        m = (lo + hi) / 2
        lo, hi = (m, hi) if bp(m, R, r, T) < s else (lo, m)
    return lo

rows = legs(0.02, 0.4, 0.05)
print("Año  Superv.   VP prima  VP dev.  VP prot.")
for t, s, a, b, c in rows:
    print(f"{t:.0f}    {s:.4f}    {a:.4f}   {b:.4f}  {c:.4f}")
print("Total         " + "  ".join(
    f"{sum(q[i] for q in rows):.4f}" for i in (2, 3, 4)))
D, P = total(rows)
print(f"Pagos {D:.4f}, protección {P:.4f}, spread {P/D*1e4:.2f}bp")
print("Valor para el vendedor de un contrato a 150bp",
      f"{D*0.015-P:+.4f}")
print(f"CDS binario {P/0.6/D*1e4:.1f}bp")
print("Tasa de riesgo implícita en 100bp",
      f"{implied(100, 0.4)*100:.2f}%")
print("Recuperación 0, 40, 60%:",
      *(f"{bp(.02, R, .05):.1f}" for R in (0, .4, .6)))
print("Plazo 1, 5, 10 años:    ",
      *(f"{bp(.02, .4, .05, T):.1f}" for T in (1, 5, 10)))
print("Pagos/año 1, 2, 4:      ",
      *(f"{bp(.02, .4, .05, 5, f):.2f}" for f in (1, 2, 4)))
