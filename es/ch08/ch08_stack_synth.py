# Fórmulas de híbridos, CoCo y diferenciales por prelación
# (entradas del libro, no son emisiones reales)
def pv(cfs, y):
    return sum(c / (1 + y) ** k for k, c in enumerate(cfs, 1))

def perp(pe, pd=0.0, y=0.055):     # val de A08.js
    late = 4.5 * (1 - pd)
    call = pv([5] * 4 + [105], y)
    ext = pv([5] * 5 + [late] * 24 + [late + 100], y)
    return call, ext, (1 - pe) * call + pe * ext

for pd in (0, 0.5):
    c, e, x = perp(0.3, pd)
    print(f"Diferimiento {pd:.0%}: call {c:.2f} extensión {e:.2f}"
          f" esperado {x:.2f} frente al call {x - c:+.2f}")

plain = pv([7] * 4 + [107], 0.06)  # CoCo: amortización total del principal
print("CoCo", *(f"{p:.0%} {(1 - p) * plain:.2f}"
               for p in (0, 0.05, 0.10, 0.20)))
print("Prelación", *(f"recuperación {r:.0%} {0.02 * (1 - r) * 1e4:.0f} bp"
                    for r in (0.6, 0.4, 0.2)))

def stack(lam=0.015, rb=0.25, pe=0.40, pt=0.05):   # sp de A16.js
    a, b = lam * 0.4, lam * (1 - rb)
    c = b + pe * 0.012
    d = c + pt * 0.7 * max(lam, 0.005) * 8
    return [f"{x * 1e4:.1f}" for x in (a, b, c, d)]

print("Cuatro capas (bp): sénior subordinado híbrido CoCo")
for name, k in [("valores iniciales", {}),
                ("tasa de riesgo 3%", {"lam": 0.03}),
                ("recuperación subordinada 0%", {"rb": 0.0}),
                ("extensión 0%", {"pe": 0.0}),
                ("activación 20%", {"pt": 0.2}),
                ("tasa de riesgo 0.2%", {"lam": 0.002})]:
    print(f"  {name}:", *stack(**k))
