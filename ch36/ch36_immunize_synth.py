"""36장: 면역화 화면의 식을 옮기고 화면 밖의 경우를 넣는다.
입력은 모두 가정이다(부채 100, 평탄 4%, 무이표 자산 둘)."""
from math import exp
L0 = 100 * exp(-0.04 * 5)          # 부채의 현재가치

def surplus(d1, dL, d2, A1=2, A2=10):
    """짧은 자산·부채·긴 자산에 준 충격(bp) 뒤의 잉여."""
    w = min(1, max(0, (5 - A1) / (A2 - A1)))
    f = lambda d, T: L0 * exp(-d / 1e4 * T)
    asset = (1 - w) * f(d1, A1) + w * f(d2, A2)
    return asset - f(dL, 5), w

w = surplus(0, 0, 0)[1]
print(f"부채 현가 {L0:.2f}, 긴 자산 비중 {w:.1%}")
for s in (-200, -100, 0, 50, 100, 200):
    print(f"{s:+5d}bp 잉여 {surplus(s, s, s)[0]:+.4f}")

print("[1] 만기 조합: 비중, 듀레이션, 분산, ±100bp 잉여")
for A1, A2 in ((4, 6), (3, 7), (2, 10), (1, 30), (6, 10)):
    up, w = surplus(100, 100, 100, A1, A2)
    dn, _ = surplus(-100, -100, -100, A1, A2)
    m = (1 - w) * A1 + w * A2
    var = (1 - w) * A1**2 + w * A2**2 - m * m
    print(f"{A1}년·{A2}년 {w:.1%} {m:.2f} {var:.0f}"
          f" {up:+.4f}/{dn:+.4f}")

print("[2] 곡선이 비틀리면(2년·5년·10년 충격 bp)")
for d in ((-25, 0, 25), (25, 0, -25), (0, -25, 0)):
    print(d, f"{surplus(*d)[0]:+.4f}")

print("[3] 비중을 두고 시간이 흐르거나 금리가 움직이면")
for t, s in ((2, 0), (3, 0), (4, 0), (0, .01), (0, -.01)):
    m1, m2 = max(2 - t, 0), 10 - t   # 만기 뒤는 현금
    a, b = 0.625 * exp(-s * m1), 0.375 * exp(-s * m2)
    gap = (a * m1 + b * m2) / (a + b) - (5 - t)
    print(f"{t}년 뒤, {s * 1e4:+.0f}bp:", f"{gap:+.3f}년")
