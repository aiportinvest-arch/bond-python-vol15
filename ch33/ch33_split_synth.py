# D03 화면의 dec(5년, 쿠폰 4%, 연 1회 이자)를 옮긴다.
# 입력은 화면의 처음 값과 가정한 값이다.
from math import ceil

def bond(c, y, T):  # bondFrac, 연 1회 이자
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
    acc = 100 * c * ((1 - (5 - h) % 1) % 1)  # 경과이자
    clean = lambda y: bond(c, y, 5 - h)[0] - acc
    k, x = Ph / P0, (dr + ds) / 1e4
    p = dict(캐리=100 * c * h / P0,
             롤다운=clean(y0 - slope * h) / P0 - 1,
             금리=-md * dr / 1e4 * k,
             스프레드=-md * ds / 1e4 * k,
             볼록성=.5 * cx * x * x * k)
    tot = (clean(y0 - slope * h + x) + 100 * c * h) / P0 - 1
    return p, sum(p.values()), tot

def zero(f, lo, hi):  # 이분법
    for _ in range(60):
        m = (lo + hi) / 2
        lo, hi = (m, hi) if f(m) > 0 else (lo, m)
    return lo

if __name__ == "__main__":
    p, s, t = dec()
    print(" ".join(f"{k} {v:+.3%}" for k, v in p.items()))
    print(f"합 {s:+.3%}, 재가격 {t:+.3%}, 잔차 {s - t:+.4%}")
    print("합, 재가격, 잔차, 롤다운")
    CASE = {"보유 1년": dict(h=1), "기울기 0": dict(slope=0),
            "금리 +100bp": dict(dr=100),
            "금리 −100bp": dict(dr=-100),
            "금리 +200, 스프레드 +100": dict(dr=200, ds=100),
            "시작 수익률 6%": dict(y0=.06)}
    for nm, kw in CASE.items():
        q, s, t = dec(**kw)
        print(f"{s:+8.3%} {t:+8.3%} {s - t:+.3%}"
              f" {q['롤다운']:+.3%} {nm}")
    print("손익분기 금리 상승(스프레드 변화 0)")
    for h in (.25, .5, 1):
        q = dec(h=h, dr=0, ds=0)[0]
        md = bond(.04, .04, 5 - h)[1]
        near = (q["캐리"] + q["롤다운"]) / md * 1e4
        root = zero(lambda b: dec(h=h, dr=b, ds=0)[2], 0, 400)
        print(f"  {h}년: 화면 식 {near:.1f}bp, 재가격 {root:.1f}bp")
    up = bond(.04, .04, 4.75)[0] / 100 - 1
    print(f"경과이자를 안 빼면: 가격 {up:+.2%}, 캐리까지 {up + .01:+.2%}")
