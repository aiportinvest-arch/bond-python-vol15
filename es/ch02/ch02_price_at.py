# Capítulo 2: fórmula de precio de la pantalla de bonos del Tesoro
# (A01) y derivada numérica (datos del texto: 4%, 4%, 10 años,
# 2 cupones al año).
def price_at(y, c=.04, f=2, T=10, d=182, conv="kr"):
    n, B, p = T * f, {1: 365, 2: 182, 4: 91}[f], 0.0
    i, w = y / f, min(d, B) / B  # fracción hasta el próximo cupón
    for k in range(n):
        cf = 100 * c / f + (100 if k == n - 1 else 0)
        p += cf / ((1 + i) ** k * (1 + i * w) if conv == "kr"
                   else (1 + i) ** (k + w))
    return p

def risk(y, h=1e-5, **kw):  # diferencias centrales
    P, u, d = (price_at(y + s, **kw) for s in (0, h, -h))
    return P, (d - u) / (2 * h * P), (u + d - 2 * P) / (P * h * h)

def closed(c, y, T, f=2):  # fórmula de bond en el motor
    P = W = X = 0.0
    for k in range(1, T * f + 1):
        t, g = k / f, 1 + y / f
        v = 100 * (c / f + (k == T * f)) / g ** k
        P += v; W += t * v; X += v * t * (t + 1 / f) / g ** 2
    return P, W / P / (1 + y / f), X / P

if __name__ == "__main__":
    P, md, cx = risk(.04)
    print("Derivada numérica", *(f"{x:.3f}" for x in (P, md, cx)))
    print("Fórmula del motor",
          *(f"{x:.3f}" for x in closed(.04, .04, 10)))
    print("\n    bp    Exacto Solo dur. 2.º orden")
    for bp in (-200, -100, 100, 200):
        x = bp / 1e4; a = -md * x
        q = price_at(.04 + x) / P - 1; b = a + cx * x * x / 2
        print(f"{bp:>6}{q:>+10.2%}{a:>+10.2%}{b:>+10.2%}")
    print("\n  Días     Coreana   EE. UU.   Sin cupón (coreana)")
    for d in (182, 91, 1):
        a, b = (price_at(.04, d=d, conv=x) for x in ("kr", "us"))
        cl = a - 2 * (1 - d / 182)
        print(f"{d:>6}{a:>12.4f}{b:>10.4f}{cl:>12.4f}")
