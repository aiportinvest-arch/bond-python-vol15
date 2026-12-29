# Revalue the five hypothetical holdings of the Q02 screen.
# Python version of bondFrac, priceShift and SCEN (fi-engine.js).
from math import ceil

HOLD = [  # name, coupon %, years left, yield %, face (KRW m), buy, call
    ("KTB", 3.125, 4.2, 3.35, 3000, 99.8, 0),
    ("Bank", 3.60, 2.6, 3.70, 2000, 100.1, 0),
    ("Corporate", 4.10, 3.4, 4.05, 1500, 100.0, 0),
    ("Hybrid", 5.30, 12, 5.60, 1000, 100.0, 5),
    ("USD", 4.25, 6.5, 4.60, 1200, 99.0, 0)]

def flows(c, T, f=2):  # back from maturity in steps of 1/f year
    n = max(1, ceil(T * f - 1e-9))
    ts = [T - k / f for k in range(n - 1, -1, -1)]
    return [(t, 100 * c / f + 100 * (t == T))
            for t in ts if t > 1e-12]

def price(cf, y, sh=lambda t: 0, f=2): # shock sh(t) by time, bp
    return sum(a / (1 + (y + sh(t) / 1e4) / f) ** (f * t)
               for t, a in cf)

def mod_dur(cf, y, f=2):
    pv = [(t, a / (1 + y / f) ** (f * t)) for t, a in cf]
    mac = sum(t * v for t, v in pv) / sum(v for _, v in pv)
    return mac / (1 + y / f)

def piece(*pts):  # piecewise linear, flat at both ends
    def g(t):
        if t <= pts[0][0]: return pts[0][1]
        for (a, u), (b, w) in zip(pts, pts[1:]):
            if t <= b: return u + (w - u) * (t - a) / (b - a)
        return pts[-1][1]
    return g

SCEN = {"Parallel +100": lambda t: 100,
        "Parallel −100": lambda t: -100,
        "Steepener": piece((0, -25), (30, 25)),
        "Flattener": piece((0, 25), (30, -25)),
        "Butterfly": piece((2, 25), (10, -25), (30, 25)),
        "Short-end shock": piece((2, 100), (5, 0)),
        "Long-end shock": piece((5, 0), (10, 100))}

def value(hold):  # cash flows, yield, face, price, MD
    out = []
    for nm, c, T, y, face, buy, call in hold:
        cf = flows(c / 100, T); P = price(cf, y / 100)
        out.append((cf, y / 100, face, P, mod_dur(cf, y / 100)))
    return out

def total(R):  # total market value, weighted MD
    val = [r[2] * r[3] / 100 for r in R]
    return sum(val), sum(v * r[4] for v, r in zip(val, R)) / sum(val)

def pnl(R, sh):
    return sum((price(r[0], r[1], sh) - r[3]) * r[2] / 100
               for r in R)

if __name__ == "__main__":
    R = value(HOLD); V, D = total(R)
    print("Price, accrued, duration, unrealised P&L (KRW million)")
    for h, r in zip(HOLD, R):
        acc = h[1] / 2 * (1 - 2 * r[0][0][0])
        gain = (r[3] - acc - h[5]) * h[4] / 100
        print(f"{r[3]:7.3f} {acc:.3f} {r[4]:.2f} {gain:+6.2f} {h[0]}")
    print(f"Market value KRW {V:,.1f} million, duration {D:.2f} y")
    for k, sh in SCEN.items(): print(f"{pnl(R, sh):+7.1f} {k}")
    print(f"+100bp duration approximation {-D * .01 * V:+.1f}")
    Q = value([h[:2] + (h[6] or h[2],) + h[3:] for h in HOLD])
    print(f"Call year as maturity: hybrid MD"
          f" {R[3][4]:.2f} → {Q[3][4]:.2f}")
    print(f"  Portfolio {total(Q)[1]:.2f} y, +100bp"
          f" {pnl(Q, SCEN['Parallel +100']):+.1f}")
