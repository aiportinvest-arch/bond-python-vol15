# Tres partes del rendimiento a 1 año de un bono extranjero
# (solo usa las entradas del libro)
BASE = dict(loc=0.0494, rk=0.028, rf=0.0395, b=-0.0040)

def calc(h, fx, loc, rk, rf, b):   # calc de A05.js
    hc = (rk + b - rf) * h
    fxe = fx * (1 - h)
    return hc, fxe, loc + hc + fxe

def p(x):
    return f"{round(x * 100, 2) + 0.0:+.2f}%"

hc, fxe, tot = calc(1.0, 0.0, **BASE)
print("Cobertura", p(hc), "FX", p(fxe), "Total", p(tot))
print("FX      Cob.0% 50%    100%")
for fx in (-0.10, -0.05, 0.0, 0.05, 0.10):
    print(p(fx), *(p(calc(h, fx, **BASE)[2]) for h in (0, 0.5, 1)))

# Descuento a plazo, y el valor al multiplicar en vez de sumar
fwd = (1 + 0.028 - 0.0040) / (1 + 0.0395) - 1
print(f"Plazo - spot {1300 * fwd:+.2f} KRW", p(fwd))
print("Cobertura 100%: suma", p(tot),
      "producto", p(1.0494 * (1 + fwd) - 1))
print("FX -10%, cobertura 0%: suma", p(0.0494 - 0.1),
      "producto", p(1.0494 * 0.9 - 1))
for rk in (0.020, 0.028, 0.035, 0.0435, 0.050):
    hc, _, tot = calc(1, 0, **{**BASE, "rk": rk})
    print("Tasa KRW", p(rk), "Cobertura", p(hc), "Total", p(tot))
