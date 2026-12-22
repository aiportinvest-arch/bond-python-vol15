# P03 비교 표, P04 위험 기여, Q09 묶음 평균을 다시 구한다.
from statistics import mean, stdev
from ch31_etf_data import Etf, NAME, W0, cross, root

E = Etf(root("ch31/out/ch31_basket.txt"))
print("[P03] 누적, 변동성, 최대 낙폭, 듀레이션±오차(n)")
for c in NAME:
    p = [x[1] for x in E.px(c)[-253:]]
    r = [b / a - 1 for a, b in zip(p, p[1:])]
    dd = min(x / max(p[:i + 1]) - 1 for i, x in enumerate(p))
    d, se, n = E.dur(c)
    print(f"{p[-1] / p[0] - 1:+.1%} {stdev(r) * 252 ** .5:.1%}"
          f" {dd:5.1%} {d:.2f}±{se:.2f} ({n}) {NAME[c]}")

W = {c: E.weekly(E.px(c)) for c in NAME}
weeks = sorted(set.intersection(*map(set, W.values())))[-53:]
R = [[W[c][k] for k in weeks] for c in NAME]
w, T = list(W0.values()), len(weeks)
S = [[cross(a, b) / (T - 1) for b in R] for a in R]
sw = [sum(s * x for s, x in zip(row, w)) for row in S]
var = sum(a * b for a, b in zip(w, sw))
Dp = sum(a * E.dur(c)[0] for c, a in W0.items())
print(f"[P04] {T}주 {weeks[0]} ~ {weeks[-1]}")
print(" 비중, 위험 몫")
for c, a, b in zip(NAME, w, sw):
    print(f"{a:4.0%} {a * b / var:6.1%} {NAME[c]}")
L = sorted(-sum(a * r[t] for a, r in zip(w, R))
           for t in range(T))
v95 = L[-(-95 * T // 100) - 1]  # ceil(0.95T)번째
tail = [x for x in L if x >= v95]
alone = sum(a * (S[i][i] * 52) ** .5 for i, a in enumerate(w))
print(f"변동성 {(var * 52) ** .5:.2%}(따로 재어 평균 {alone:.2%}),"
      f" 듀레이션 {Dp:.2f}")
print(f"95% VaR {v95:.2%}, ES {mean(tail):.2%}({len(tail)}주)")

print("[Q09] 묶음 듀레이션: 전부 / 국내 금리 자료 없음")
GROUP = {"단기": "157450 214980 469830 SHY", "종합":
         "273130 356540 385540 436140 451540 AGG BND"}
for g, codes in GROUP.items():
    d = {c: E.dur(c)[0] for c in codes.split()}
    keep = [x for x in d.values() if x > .1]  # 0.1년 이하 제외
    us = [x for c, x in d.items() if not E.is_kr(c)]
    print(f"{g} {mean(keep):.2f}({len(keep)}종)"
          f" / {mean(us):.2f}({len(us)}종)")
