# Capítulo 4: valor y OAS de un bono rescatable (con call)
# en un árbol de Ho-Lee.
from math import exp, sqrt

def bisect(f, a, b):  # el motor usa Brent; la solución es igual
    up = f(a) > 0
    for _ in range(60):
        m = (a + b) / 2
        if (f(m) > 0) == up: a = m
        else: b = m
    return (a + b) / 2

def tree(r0=.04, sig=.01, T=5, steps=50):
    dt, Q, rates = T / steps, [1.0], []
    for i in range(steps):
        w = sig * sqrt(dt)
        off = [w * (2 * j - i) for j in range(i + 1)]
        disc = lambda t: [q * exp(-(t + o) * dt)
                          for q, o in zip(Q, off)]
        tgt = exp(-r0 * (i + 1) * dt)  # precio según la curva
        t0 = bisect(lambda t: sum(disc(t)) - tgt, -.5, .5)
        rates.append([t0 + o for o in off])
        d = [x / 2 for x in disc(t0)]
        Q = [x + y for x, y in zip(d + [0], [0] + d)]
    return rates, dt

def value(tr, c=.05, call=None, put=None, oas=0.0, first=1,
          every=False, accrue=False):
    rates, dt = tr; per = round(1 / dt)
    V = [100.0] * (len(rates) + 1)
    for i in range(len(rates) - 1, -1, -1):
        cp = 100 * c if (i + 1) % per == 0 else 0.0
        V = [((u + d) / 2 + cp) * exp(-(r + oas) * dt)
             for d, u, r in zip(V, V[1:], rates[i])]
        ok = every or i % per == 0
        if ok and i > 0 and i * dt >= first - 1e-9:
            ai = 100 * c * (i % per) / per * accrue
            if call: V = [min(v, call + ai) for v in V]
            if put: V = [max(v, put) for v in V]
    return V[0]

def oas(tr, mkt, **kw):
    f = lambda s: value(tr, oas=s, **kw) - mkt
    return bisect(f, -.2, .2) * 1e4

if __name__ == "__main__":
    b = tree(); s0, c0 = value(b), value(b, call=100)
    print("Δ tasa       Bono  Con call   (variación)")
    P = {}
    for x in (-100, -25, 0, 25, 100):
        t = tree(.04 + x / 1e4)
        s, c = P[x] = value(t), value(t, call=100)
        print(f"{x:>+5}bp{s:>10.3f}{c:>10.3f}"
              f"{s / s0 - 1:>+9.2%}{c / c0 - 1:>+8.2%}")
    for k, nm in ((0, "Bono simple:"), (1, "Con call:")):
        u, d, m = P[25][k], P[-25][k], P[0][k]
        dur, cx = (d - u) / m / .005, ((u + d) / m - 2) / .0025 ** 2
        print(nm, f"duración efectiva {dur:.2f},",
              f"convexidad {cx:.1f}")
    print("\nVol.   Con call Val.call  OAS (precio 100)")
    for s in (.002, .005, .01, .02):
        t = tree(sig=s); v = value(t, call=100)
        g, o = value(t) - v, oas(t, 100, call=100)
        print(f"{s * 100:.1f}pp{v:>10.3f}{g:>9.3f}{o:>9.1f}bp")
    a, p = value(b, c=.03), value(b, c=.03, put=100)
    print(f"\nCon put (cupón 3%): {a:.3f} → {p:.3f}")
