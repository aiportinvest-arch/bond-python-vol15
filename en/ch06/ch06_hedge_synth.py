# Three parts of a 1-year foreign bond return (textbook inputs only)
BASE = dict(loc=0.0494, rk=0.028, rf=0.0395, b=-0.0040)

def calc(h, fx, loc, rk, rf, b):   # calc in A05.js
    hc = (rk + b - rf) * h
    fxe = fx * (1 - h)
    return hc, fxe, loc + hc + fxe

def p(x):
    return f"{round(x * 100, 2) + 0.0:+.2f}%"

hc, fxe, tot = calc(1.0, 0.0, **BASE)
print("Hedge", p(hc), "FX", p(fxe), "Total", p(tot))
print("FX      Hdg 0% 50%    100%")
for fx in (-0.10, -0.05, 0.0, 0.05, 0.10):
    print(p(fx), *(p(calc(h, fx, **BASE)[2]) for h in (0, 0.5, 1)))

# Forward discount, and the result when multiplying instead of adding
fwd = (1 + 0.028 - 0.0040) / (1 + 0.0395) - 1
print(f"Forward - spot KRW {1300 * fwd:+.2f}", p(fwd))
print("Hedge 100%: added", p(tot),
      "multiplied", p(1.0494 * (1 + fwd) - 1))
print("FX -10%, hedge 0%: added", p(0.0494 - 0.1),
      "multiplied", p(1.0494 * 0.9 - 1))
for rk in (0.020, 0.028, 0.035, 0.0435, 0.050):
    hc, _, tot = calc(1, 0, **{**BASE, "rk": rk})
    print("KRW rate", p(rk), "Hedge", p(hc), "Total", p(tot))
