# ch17_cds_legs.py - CDS 두 레그를 연도별로 펼치고 스프레드를 구한다.
# 교재 예제 입력(위험률 2%, 회수율 40%, 금리 5%, 5년).
from math import exp

def legs(lam, R, r, T=5, f=1):
    S, rows = lambda t: exp(-lam * t), []
    for j in range(1, round(T * f) + 1):
        t, dp = j / f, S((j - 1) / f) - S(j / f)
        mid = exp(-r * (j - 0.5) / f)     # 기간 한가운데 할인
        rows.append((t, S(t), S(t) * exp(-r * t) / f,
                     0.5 * dp * mid / f, (1 - R) * dp * mid))
    return rows

def total(rows):                          # 지급 PV, 보전 PV
    return sum(q[2] + q[3] for q in rows), sum(q[4] for q in rows)

def bp(*a):
    d, p = total(legs(*a)); return p / d * 1e4

def implied(s, R, r=0.05, T=5):           # 이분법 역산
    lo, hi = 1e-9, 2.0
    for _ in range(80):
        m = (lo + hi) / 2
        lo, hi = (m, hi) if bp(m, R, r, T) < s else (lo, m)
    return lo

rows = legs(0.02, 0.4, 0.05)
print("연  생존확률  보험료PV  경과PV  보전PV")
for t, s, a, b, c in rows:
    print(f"{t:.0f}    {s:.4f}    {a:.4f}   {b:.4f}  {c:.4f}")
print("합            " + "  ".join(
    f"{sum(q[i] for q in rows):.4f}" for i in (2, 3, 4)))
D, P = total(rows)
print(f"지급 {D:.4f}, 보전 {P:.4f}, 스프레드 {P/D*1e4:.2f}bp")
print(f"150bp 계약의 매도자 가치 {D*0.015-P:+.4f}")
print(f"이항 CDS {P/0.6/D*1e4:.1f}bp")
print(f"100bp 가 뜻하는 위험률 {implied(100, 0.4)*100:.2f}%")
print("회수율 0·40·60%:", *(f"{bp(.02, R, .05):.1f}" for R in (0, .4, .6)))
print("만기 1·5·10년: ", *(f"{bp(.02, .4, .05, T):.1f}" for T in (1, 5, 10)))
print("연 1·2·4회:    ", *(f"{bp(.02, .4, .05, 5, f):.2f}" for f in (1, 2, 4)))
