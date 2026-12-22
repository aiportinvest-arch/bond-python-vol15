# C04 의 청산 일수·충격·대기 위험·환매를 옮긴다(입력은 모두 설명용 가정)
import math

PORT = [(5, 0), (30, 0.3), (40, 1), (25, 3)]    # 현금·국채·회사채·구조화
DUR, HL = 5, 5                                  # 듀레이션, 호가 폭(bp)

def imp(n, adv=50, pos=100):                    # 하루 pos/n 씩 팔 때의 비용
    return (HL / 2 + HL * math.sqrt(pos / n / adv)) / 1e4 * DUR

def wait(n):                                    # 화면의 근사: √(n/3)
    return 1.65 * DUR * 5 / 1e4 * math.sqrt(n / 3)

def wait2(n):                                   # 하루 끝에 1/n 씩 팔 때의 합
    return wait(3) * math.sqrt(sum((k / n) ** 2 for k in range(1, n + 1)))

print("[1] 일수: 충격 + 대기 위험 = 합계 (대기 위험을 정확히 더한 합계)")
for n in (1, 2, 3, 5, 10, 20):
    print(f"  {n:2d}일 {imp(n):.3%} + {wait(n):.3%} = {imp(n) + wait(n):.3%}"
          f"  ({imp(n) + wait2(n):.3%})")
print("[2] 거래량: 참여율 20% 청산 일수와 합계 | 제약 없는 최소 일수와 합계")
for adv in (50, 20, 10):
    f = lambda n: imp(n, adv) + wait(n)
    d, o = math.ceil(100 / (0.2 * adv) - 1e-9), min(range(1, 61), key=f)
    print(f"  {adv}억원  {d}일 {f(d):.3%} | {o}일 {f(o):.3%}"
          f" (하루에 거래량의 {100 / o / adv:.0%})")
print("[3] 환매: 남은 구성 / 구조화 비중 / 급매 비용 / 남은 투자자 손실")
for need in (10, 30, 50, 70, 90):
    left, cost, rem = [], 0.0, need
    for w, m in PORT:
        s = min(w, rem)
        rem, cost = rem - s, cost + s / 100 * m * imp(1)
        left.append(w - s)
    print(f"  {need}%  {left}  {left[3] / sum(left):.0%}  {cost:.3%}"
          f"  {cost / (1 - need / 100):.3%}")
