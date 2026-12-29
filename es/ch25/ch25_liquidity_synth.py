# Traslada de C04 los días de liquidación, el impacto, el riesgo de
# espera y los rescates (todos los datos son supuestos ilustrativos)
import math

# efectivo, bonos del Tesoro, bonos corporativos, estructurados
PORT = [(5, 0), (30, 0.3), (40, 1), (25, 3)]
DUR, HL = 5, 5              # duración, diferencial compra-venta (bp)

def imp(n, adv=50, pos=100):    # costo de vender pos/n por día
    return (HL / 2 + HL * math.sqrt(pos / n / adv)) / 1e4 * DUR

def wait(n):                    # aproximación de la pantalla: √(n/3)
    return 1.65 * DUR * 5 / 1e4 * math.sqrt(n / 3)

def wait2(n):                   # suma al vender 1/n al final de cada día
    return wait(3) * math.sqrt(sum((k / n) ** 2 for k in range(1, n + 1)))

print("[1] Días: impacto + riesgo de espera = total"
      " (total con el riesgo de espera exacto)")
for n in (1, 2, 3, 5, 10, 20):
    print(f"  {n:2d} d {imp(n):.3%} + {wait(n):.3%}"
          f" = {imp(n) + wait(n):.3%}"
          f"  ({imp(n) + wait2(n):.3%})")
print("[2] Volumen diario (cientos de millones de KRW):"
      " días y total con participación del 20%"
      " | días óptimos y total sin restricción")
for adv in (50, 20, 10):
    f = lambda n: imp(n, adv) + wait(n)
    d = math.ceil(100 / (0.2 * adv) - 1e-9)
    o = min(range(1, 61), key=f)
    print(f"  {adv}  {d} d {f(d):.3%} | {o} d {f(o):.3%}"
          f" ({100 / o / adv:.0%} del volumen diario)")
print("[3] Rescate: cartera restante / peso de estructurados"
      " / costo de venta forzada / pérdida de quienes permanecen")
for need in (10, 30, 50, 70, 90):
    left, cost, rem = [], 0.0, need
    for w, m in PORT:
        s = min(w, rem)
        rem, cost = rem - s, cost + s / 100 * m * imp(1)
        left.append(w - s)
    print(f"  {need}%  {left}  {left[3] / sum(left):.0%}  {cost:.3%}"
          f"  {cost / (1 - need / 100):.3%}")
