# ch13_els_synth.py — 엔진 난수(mulberry32)와 A18 의 반복문을
# 파이썬으로 옮긴 ELS 시뮬레이션. 조건은 모두 설명용 가정이다.
import math

NP, T, R = 10000, 3, 0.03
NOBS, STEPS, DT, MASK = T * 2, T * 52, 1 / 52, 0xFFFFFFFF

def gauss(a):                   # fi-engine.js:79-84
    def u():
        nonlocal a
        a = (a + 0x6D2B79F5) & MASK
        t = ((a ^ (a >> 15)) * (a | 1)) & MASK
        t ^= (t + (((t ^ (t >> 7)) * (t | 61)) & MASK)) & MASK
        return (t ^ (t >> 14)) / 4294967296
    while True:
        x, y = 2 * u() - 1, 2 * u() - 1
        r = x * x + y * y
        if 0 < r < 1:
            f = math.sqrt(-2 * math.log(r) / r)
            yield x * f
            yield y * f

def paths(vol, seed=7):  # 관측일 주가와 최저가
    g, out = gauss(seed), []
    m, sd = (R - vol * vol / 2) * DT, vol * math.sqrt(DT)
    for _ in range(NP):
        x = mn = 0.0
        px, lo = [], []
        for s in range(1, STEPS + 1):
            x += m + sd * next(g)
            mn = min(mn, x)
            if s % 26 == 0:
                px.append(math.exp(x))
                lo.append(math.exp(mn))
        out.append((px, lo))
    return out

def run(ps, b0=0.90, sd=0.05, ki=0.60):
    cnt, touch, held, loss, base, cpn = [0] * NOBS, 0, 0, [], 0, 0
    bar = [max(0.3, b0 - sd * k) for k in range(NOBS)]
    for px, lo in ps:
        k = next((i for i in range(NOBS - 1) if px[i] >= bar[i]),
                 NOBS - 1)      # 상환 회차, 마지막은 만기
        t, end, hit = (k + 1) / 2, px[-1], lo[-1] < ki
        cnt[k] += 1
        touch += hit            # 화면: 상환 뒤에 닿아도 센다
        held += lo[k] < ki      # 들고 있는 동안 닿은 경로만
        won = k < NOBS - 1 or end >= bar[-1]
        lost = hit and not won and end < 1
        if lost:
            loss.append(end)
        d = math.exp(-R * t)    # 원금·쿠폰을 따로 할인
        base, cpn = base + d * (end if lost else 1), cpn + d * t * won
    n = len(ps)
    return dict(
        cnt=[c / n for c in cnt], early=1 - cnt[-1] / n,
        touch=touch / n, held=held / n, loss=len(loss) / n,
        ends=loss, value=100 * (base + 0.08 * cpn) / n,
        fair=(n - base) / cpn)

if __name__ == "__main__":
    P = {v: paths(v) for v in (0.25, 0.40, 0.60)}
    b, e = run(P[0.25]), run(P[0.25])["ends"]
    print("[1] 회차별 상환", " ".join(f"{c:.2%}" for c in b["cnt"]))
    print("[2] 변동성 조기상환  터치  보유중터치  손실   가치  적정쿠폰")
    for v, p in P.items():
        r = run(p)
        print(f"    {v:4.0%}  {r['early']:6.1%}  {r['touch']:6.1%}"
              f"  {r['held']:6.1%}  {r['loss']:6.1%}"
              f"  {r['value']:6.2f}  {r['fair']:6.2%}")
    print(f"[3] 손실 경로의 만기 주가: 최저 {min(e):.1%},"
          f" 평균 {sum(e) / len(e):.1%}, 최고 {max(e):.1%}")
    print("[4] 낙인 / 터치 / 손실 (변동성 25%)")
    for ki in (0.5, 0.6, 0.7, 0.8):
        r = run(P[0.25], ki=ki)
        print(f"    {ki:4.0%}  {r['touch']:6.2%}  {r['loss']:6.2%}")
    print("[5] 스텝다운 / 조기상환 / 손실 / 적정 쿠폰")
    for sd in (0, 0.05, 0.08):
        r = run(P[0.25], sd=sd)
        print(f"    {sd * 100:.0f}%p  {r['early']:6.1%}"
              f"  {r['loss']:6.2%}  {r['fair']:6.2%}")
