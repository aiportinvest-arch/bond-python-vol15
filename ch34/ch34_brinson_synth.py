# D04 화면의 브린슨 분해와 채권 요인 분해를 옮긴다.
# 벤치마크 비중·수익은 화면이 쓰는 교재 예시 고정값이다.
WB, RB = (.4, .4, .2), (.025, .045, .09)
NM = ("국채", "회사채", "기타")
dot = lambda a, b: sum(x * y for x, y in zip(a, b))

def brinson(wp, rp):  # 구간별 배분, 선택, 상호작용
    R = dot(WB, RB)
    rows = [((p - b) * (q - R), b * (r - q), (p - b) * (r - q))
            for p, b, r, q in zip(wp, WB, rp, RB)]
    return dot(wp, rp) - R, rows

def factor(ex, wp, dD=.5, dy=-20):  # 비틀림 15%, 나비 5%
    sh = -dD * dy / 1e4
    f = [sh, sh * .15, sh * .05, (wp[1] - WB[1]) * .01]
    return f + [ex - sum(f)]

show = lambda v: " ".join(f"{x + 0:+.3%}" for x in v)
if __name__ == "__main__":
    wp, rp = (.5, .3, .2), (.03, .05, .08)
    ex, rows = brinson(wp, rp)
    print(f"벤치마크 {dot(WB, RB):.2%}, 포트 {dot(wp, rp):.2%}")
    print("배분, 선택, 상호작용")
    for n, r in zip(NM, rows): print(show(r), n)
    s = [sum(c) for c in zip(*rows)]
    print(show(s), "합계")
    print(f"|배분| {abs(s[0]):.19f}\n|선택| {abs(s[1]):.19f}")
    for n, r in zip(NM, rows): print(f"  {n} 선택 {r[1]:+.19f}")
    print("초과, 배분, 선택, 상호작용")
    for nm, w, r in (("기타 수익 9%", wp, (.03, .05, .09)),
                     ("비중을 벤치마크대로", WB, rp),
                     ("수익을 벤치마크대로", wp, RB)):
        e, q = brinson(w, r)
        print(show([e] + [sum(c) for c in zip(*q)]), nm)
    print("평행, 비틀림, 나비, 신용, 잔차")
    for dD, dy in ((.5, -20), (.5, 100), (0, -20)):
        print(show(factor(ex, wp, dD, dy)), f"{dD}년 {dy:+d}bp")
