# Q02 화면의 가상 보유 다섯 종목을 다시 평가한다.
# bondFrac·priceShift·SCEN(fi-engine.js)의 파이썬판.
from math import ceil

HOLD = [  # 이름, 쿠폰%, 잔존, 수익률%, 액면(백만원), 매입가, 콜
    ("국고", 3.125, 4.2, 3.35, 3000, 99.8, 0),
    ("은행", 3.60, 2.6, 3.70, 2000, 100.1, 0),
    ("회사", 4.10, 3.4, 4.05, 1500, 100.0, 0),
    ("신종", 5.30, 12, 5.60, 1000, 100.0, 5),
    ("달러", 4.25, 6.5, 4.60, 1200, 99.0, 0)]

def flows(c, T, f=2):  # 만기에서 거꾸로 1/f 년씩
    n = max(1, ceil(T * f - 1e-9))
    ts = [T - k / f for k in range(n - 1, -1, -1)]
    return [(t, 100 * c / f + 100 * (t == T))
            for t in ts if t > 1e-12]

def price(cf, y, sh=lambda t: 0, f=2): # 시점별 충격 sh(t), bp
    return sum(a / (1 + (y + sh(t) / 1e4) / f) ** (f * t)
               for t, a in cf)

def mod_dur(cf, y, f=2):
    pv = [(t, a / (1 + y / f) ** (f * t)) for t, a in cf]
    mac = sum(t * v for t, v in pv) / sum(v for _, v in pv)
    return mac / (1 + y / f)

def piece(*pts):  # 꺾은선, 양 끝은 평평
    def g(t):
        if t <= pts[0][0]: return pts[0][1]
        for (a, u), (b, w) in zip(pts, pts[1:]):
            if t <= b: return u + (w - u) * (t - a) / (b - a)
        return pts[-1][1]
    return g

SCEN = {"평행 +100": lambda t: 100, "평행 −100": lambda t: -100,
        "스티프닝": piece((0, -25), (30, 25)),
        "플래트닝": piece((0, 25), (30, -25)),
        "나비": piece((2, 25), (10, -25), (30, 25)),
        "단기 충격": piece((2, 100), (5, 0)),
        "장기 충격": piece((5, 0), (10, 100))}

def value(hold):  # 현금흐름, 수익률, 액면, 가격, MD
    out = []
    for nm, c, T, y, face, buy, call in hold:
        cf = flows(c / 100, T); P = price(cf, y / 100)
        out.append((cf, y / 100, face, P, mod_dur(cf, y / 100)))
    return out

def total(R):  # 시가 합, 가중 MD
    val = [r[2] * r[3] / 100 for r in R]
    return sum(val), sum(v * r[4] for v, r in zip(val, R)) / sum(val)

def pnl(R, sh):
    return sum((price(r[0], r[1], sh) - r[3]) * r[2] / 100
               for r in R)

if __name__ == "__main__":
    R = value(HOLD); V, D = total(R)
    print("가격, 경과이자, 듀레이션, 평가손익(백만원)")
    for h, r in zip(HOLD, R):
        acc = h[1] / 2 * (1 - 2 * r[0][0][0])
        gain = (r[3] - acc - h[5]) * h[4] / 100
        print(f"{r[3]:7.3f} {acc:.3f} {r[4]:.2f} {gain:+6.2f} {h[0]}")
    print(f"시가 {V:,.1f}백만원, 듀레이션 {D:.2f}년")
    for k, sh in SCEN.items(): print(f"{pnl(R, sh):+7.1f} {k}")
    print(f"+100bp 듀레이션 근사 {-D * .01 * V:+.1f}")
    Q = value([h[:2] + (h[6] or h[2],) + h[3:] for h in HOLD])
    print(f"콜 연도를 만기로: 신종 MD {R[3][4]:.2f} → {Q[3][4]:.2f}")
    print(f"  포트 {total(Q)[1]:.2f}년, +100bp"
          f" {pnl(Q, SCEN['평행 +100']):+.1f}")
