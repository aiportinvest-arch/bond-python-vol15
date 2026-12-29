# Traslada el dec de la pantalla D03 (5 años, cupón 4%, interés
# anual). Las entradas son los valores iniciales de la pantalla
# y valores supuestos.
from math import ceil

def bond(c, y, T):  # bondFrac, interés una vez al año
    n = ceil(T - 1e-9)
    ts = [T - k for k in range(n - 1, -1, -1)]
    pv = [(100 * c + 100 * (t == T)) / (1 + y) ** t for t in ts]
    P = sum(pv)
    md = sum(t * v for t, v in zip(ts, pv)) / P / (1 + y)
    cx = sum(v * t * (t + 1) for t, v in zip(ts, pv))
    return P, md, cx / P / (1 + y) ** 2

def dec(y0=.04, dr=30, ds=-10, slope=.002, h=.25, c=.04):
    P0 = bond(c, y0, 5)[0]
    Ph, md, cx = bond(c, y0, 5 - h)
    acc = 100 * c * ((1 - (5 - h) % 1) % 1)  # interés devengado
    clean = lambda y: bond(c, y, 5 - h)[0] - acc
    k, x = Ph / P0, (dr + ds) / 1e4
    p = dict(Carry=100 * c * h / P0,
             Rolldown=clean(y0 - slope * h) / P0 - 1,
             Tasa=-md * dr / 1e4 * k,
             Spread=-md * ds / 1e4 * k,
             Convexidad=.5 * cx * x * x * k)
    tot = (clean(y0 - slope * h + x) + 100 * c * h) / P0 - 1
    return p, sum(p.values()), tot

def zero(f, lo, hi):  # bisección
    for _ in range(60):
        m = (lo + hi) / 2
        lo, hi = (m, hi) if f(m) > 0 else (lo, m)
    return lo

if __name__ == "__main__":
    p, s, t = dec()
    print(" ".join(f"{k} {v:+.3%}" for k, v in p.items()))
    print(f"Suma {s:+.3%}, revaluación {t:+.3%},"
          f" residuo {s - t:+.4%}")
    print("Suma, revaluación, residuo, rolldown")
    CASE = {"Tenencia 1 año": dict(h=1),
            "Pendiente 0": dict(slope=0),
            "Tasa +100bp": dict(dr=100),
            "Tasa −100bp": dict(dr=-100),
            "Tasa +200, spread +100": dict(dr=200, ds=100),
            "Rendimiento inicial 6%": dict(y0=.06)}
    for nm, kw in CASE.items():
        q, s, t = dec(**kw)
        print(f"{s:+8.3%} {t:+8.3%} {s - t:+.3%}"
              f" {q['Rolldown']:+.3%} {nm}")
    print("Alza de tasa de equilibrio (cambio de spread 0)")
    for h in (.25, .5, 1):
        q = dec(h=h, dr=0, ds=0)[0]
        md = bond(.04, .04, 5 - h)[1]
        near = (q["Carry"] + q["Rolldown"]) / md * 1e4
        root = zero(lambda b: dec(h=h, dr=b, ds=0)[2], 0, 400)
        print(f"  {h} {'año' if h == 1 else 'años'}:"
              f" fórmula de la pantalla {near:.1f}bp,"
              f" revaluación {root:.1f}bp")
    up = bond(.04, .04, 4.75)[0] / 100 - 1
    print(f"Sin restar el interés devengado: precio {up:+.2%},"
          f" con carry {up + .01:+.2%}")
