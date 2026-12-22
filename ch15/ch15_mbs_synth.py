# ch15_mbs_synth.py — A22(MBS)의 cash·pv 를 파이썬으로 다시 쓰고,
# 볼록성이 어디서 오는지 하나씩 꺼 본다. 입력은 설명용 가정이다.
import math

def bond(c, y, t, f=2):              # 2장의 채권 가격(반기)
    n = t * f
    return (sum(100 * c / f / (1 + y / f) ** k
                for k in range(1, n + 1)) + 100 / (1 + y / f) ** n)

def cpr_of(y, amp=0.35, base=0.06, cpn=0.06):
    s = 1 + math.exp(60 * (y - (cpn - 0.01)))
    return min(0.95, base + amp / s)

def cash(y, amp=0.35, cdr=0.0, cpn=0.06, n=360):   # A22.js:18-22
    smm = 1 - (1 - cpr_of(y, amp)) ** (1 / 12)
    dm, r, b, out = 1 - (1 - cdr) ** (1 / 12), cpn / 12, 100.0, []
    for k in range(1, n + 1):
        sched = b * r / (1 - (1 + r) ** -(n - k + 1)) - b * r
        dft = (b - sched) * dm
        prep = (b - sched - dft) * smm
        out.append((k, b * r, sched + prep + dft * 0.6))
        b -= sched + prep + dft
        if b <= 1e-9:
            break
    return out

def pv_of(cf, y):
    return sum((i + p) / (1 + y / 12) ** k for k, i, p in cf)

def wal(y):
    cf = cash(y)
    return sum(k / 12 * p for k, _, p in cf) / sum(c[2] for c in cf)

def risk(y, amp=0.35, d=0.005, fixed=None):   # ±50bp 로 다시 매기기
    f = lambda z: pv_of(fixed or cash(z, amp), z)
    p, a, b = f(y), f(y - d), f(y + d)
    return p, (a - b) / (2 * p * d), (a + b - 2 * p) / (p * d * d)

if __name__ == "__main__":
    p0, dur, cx = risk(0.06)
    print(f"[1] 실제 CPR {cpr_of(0.06):.2%}  WAL {wal(0.06):.2f}년"
          f"  가격 {p0:.3f}\n    유효 듀레이션 {dur:.2f}"
          f"  유효 볼록성 {cx:.1f}")
    print("[2] 금리변화  실제CPR   WAL  MBS가격  1년보유  일반채권")
    for dy in (-200, -100, 0, 100, 200):
        y = 0.06 + dy / 1e4
        m = pv_of(cash(y), y) / p0 - 1
        q = bond(0.06, y, 30) / bond(0.06, 0.06, 30) - 1
        print(f"    {dy:+4d}bp  {cpr_of(y):6.2%}  {wal(y):5.2f}"
              f"  {m:+6.2%}  {m + 0.06:+7.2%}  {q + 0.06:+7.2%}")
    print("[3] 가속폭 / 실제 CPR / 유효 듀레이션 / 유효 볼록성")
    for amp in (0, 0.10, 0.35):
        _, d, c = risk(0.06, amp)
        print(f"    {amp:4.0%}  {cpr_of(0.06, amp):6.2%}"
              f"  {d:5.2f}  {c:+7.1f}")
    c = risk(0.06, fixed=cash(0.06))[2]
    print(f"    18.40%에 묶은 현금흐름의 볼록성 {c:+.1f}")
    print("[4] 시장 금리별 볼록성:", "  ".join(
        f"{y:.0%} {risk(y)[2]:+.0f}"
        for y in (0.03, 0.05, 0.06, 0.07, 0.08)))
