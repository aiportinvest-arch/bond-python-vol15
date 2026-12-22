# ch14_elb_synth.py — A20(원금보장) 식을 파이썬으로 다시 쓰고, 발행사
# 신용과 수수료를 넣어 본다. 입력은 교재 예제와 설명용 가정이다.
import math
from statistics import NormalDist

N = NormalDist().cdf

def call(s, k, t, r, vol):           # fi-engine.js:111
    d1 = ((math.log(s / k) + (r + vol * vol / 2) * t)
          / (vol * math.sqrt(t)))
    return (s * N(d1)
            - k * math.exp(-r * t) * N(d1 - vol * math.sqrt(t)))

def calc(r=0.06, vol=0.20, t=3, k=100, n=1000, sp=0.0, fee=0.0):
    z = n * math.exp(-(r + sp) * t)  # sp = 발행사 가산
    bud = n * (1 - fee) - z
    c = call(100, k, t, r, vol) / 100 * n
    return z, bud, c, bud / c

def payoff(idx, part, n=1000, k=100):
    return n + part * n * max(idx - k, 0) / 100

if __name__ == "__main__":
    z, bud, c, p = calc()
    print(f"[1] 무이표채 {z:.2f}  예산 {bud:.2f}  콜 {c / 10:.2f}"
          f"  참여율 {p:.1%}\n    지수 120 상환금 {payoff(120, p):,.1f}")
    kr = math.exp(0.18) - 1
    print(f"[2] 포기한 이자(만기) {1000 * kr:.1f},"
          f" 손익분기 지수 {100 + 100 * kr / p:.1f}%")
    rs = (0.02, 0.03, 0.04, 0.06, 0.08)
    print("[3] 참여율: 가로 금리, 세로 변동성")
    print("         " + "".join(f"{r:8.0%}" for r in rs))
    for vol in (0.10, 0.20, 0.40, 0.60):
        print(f"    {vol:4.0%} " + "".join(
            f"{calc(r, vol)[3]:8.1%}" for r in rs))
    print("[4] 행사가 / 참여율 / 지수 100·120·150 의 상환금")
    for k in (80, 100, 120):
        p = calc(k=k)[3]
        print(f"    {k:3d}  {p:6.1%}" + "".join(
            f"  {payoff(i, p, k=k):7,.1f}" for i in (100, 120, 150)))
    print("[5] 만기별 참여율:", "  ".join(
        f"{t}년 {calc(t=t)[3]:.1%}" for t in (1, 2, 3, 5)))
    print("[6] 발행사 가산금리 / 수수료 / 참여율 / 3년 부도확률")
    for sp in (0, 0.01, 0.02):       # 회수율 40% 가정(5장)
        pd = 1 - math.exp(-sp / 0.6 * 3)
        for fee in (0, 0.02):
            print(f"    {sp * 1e4:3.0f}bp  {fee:.0%}"
                  f"  {calc(sp=sp, fee=fee)[3]:.1%}  {pd:.1%}")
