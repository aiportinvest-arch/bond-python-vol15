# Port of dec from screen D03 (5 years, 4% coupon, annual interest).
# Inputs are the screen's initial values and assumed values.
from math import ceil

def bond(c, y, T):  # bondFrac, annual interest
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
    acc = 100 * c * ((1 - (5 - h) % 1) % 1)  # accrued interest
    clean = lambda y: bond(c, y, 5 - h)[0] - acc
    k, x = Ph / P0, (dr + ds) / 1e4
    p = dict(carry=100 * c * h / P0,
             rolldown=clean(y0 - slope * h) / P0 - 1,
             rate=-md * dr / 1e4 * k,
             spread=-md * ds / 1e4 * k,
             convexity=.5 * cx * x * x * k)
    tot = (clean(y0 - slope * h + x) + 100 * c * h) / P0 - 1
    return p, sum(p.values()), tot

def zero(f, lo, hi):  # bisection
    for _ in range(60):
        m = (lo + hi) / 2
        lo, hi = (m, hi) if f(m) > 0 else (lo, m)
    return lo

if __name__ == "__main__":
    p, s, t = dec()
    print(" ".join(f"{k} {v:+.3%}" for k, v in p.items()))
    print(f"sum {s:+.3%}, repriced {t:+.3%}, residual {s - t:+.4%}")
    print("sum, repriced, residual, rolldown")
    CASE = {"1y holding": dict(h=1), "slope 0": dict(slope=0),
            "rate +100bp": dict(dr=100),
            "rate −100bp": dict(dr=-100),
            "rate +200, spread +100": dict(dr=200, ds=100),
            "starting yield 6%": dict(y0=.06)}
    for nm, kw in CASE.items():
        q, s, t = dec(**kw)
        print(f"{s:+8.3%} {t:+8.3%} {s - t:+.3%}"
              f" {q['rolldown']:+.3%} {nm}")
    print("Break-even rate rise (spread change 0)")
    for h in (.25, .5, 1):
        q = dec(h=h, dr=0, ds=0)[0]
        md = bond(.04, .04, 5 - h)[1]
        near = (q["carry"] + q["rolldown"]) / md * 1e4
        root = zero(lambda b: dec(h=h, dr=b, ds=0)[2], 0, 400)
        print(f"  {h}y: screen formula {near:.1f}bp,"
              f" repriced {root:.1f}bp")
    up = bond(.04, .04, 4.75)[0] / 100 - 1
    print(f"Without subtracting accrued interest: price {up:+.2%},"
          f" with carry {up + .01:+.2%}")
