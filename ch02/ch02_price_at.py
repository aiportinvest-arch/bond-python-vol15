# 2장: 국채 화면(A01)의 가격식과 수치 미분(교재 입력: 4%·4%·10년·연 2회).
def price_at(y, c=.04, f=2, T=10, d=182, conv="kr"):
    n, B, p = T * f, {1: 365, 2: 182, 4: 91}[f], 0.0
    i, w = y / f, min(d, B) / B  # 다음 이자까지 남은 비율
    for k in range(n):
        cf = 100 * c / f + (100 if k == n - 1 else 0)
        p += cf / ((1 + i) ** k * (1 + i * w) if conv == "kr"
                   else (1 + i) ** (k + w))
    return p

def risk(y, h=1e-5, **kw):  # 중앙 차분
    P, u, d = (price_at(y + s, **kw) for s in (0, h, -h))
    return P, (d - u) / (2 * h * P), (u + d - 2 * P) / (P * h * h)

def closed(c, y, T, f=2):  # 엔진 bond 의 공식
    P = W = X = 0.0
    for k in range(1, T * f + 1):
        t, g = k / f, 1 + y / f
        v = 100 * (c / f + (k == T * f)) / g ** k
        P += v; W += t * v; X += v * t * (t + 1 / f) / g ** 2
    return P, W / P / (1 + y / f), X / P

if __name__ == "__main__":
    P, md, cx = risk(.04)
    print("수치 미분", *(f"{x:.3f}" for x in (P, md, cx)))
    print("엔진 공식", *(f"{x:.3f}" for x in closed(.04, .04, 10)))
    print("\n충격(bp)    정확  듀레이션만  2차 근사")
    for bp in (-200, -100, 100, 200):
        x = bp / 1e4; a = -md * x
        q = price_at(.04 + x) / P - 1; b = a + cx * x * x / 2
        print(f"{bp:>6}{q:>+10.2%}{a:>+10.2%}{b:>+10.2%}")
    print("\n남은 일수   국내식    미국식   이자 빼면(국내식)")
    for d in (182, 91, 1):
        a, b = (price_at(.04, d=d, conv=x) for x in ("kr", "us"))
        cl = a - 2 * (1 - d / 182)
        print(f"{d:>6}{a:>12.4f}{b:>10.4f}{cl:>12.4f}")
