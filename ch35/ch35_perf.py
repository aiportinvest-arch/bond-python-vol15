# P05 성과평가 화면을 실제 ETF 자료로 다시 구한다(최근 52주).
import sys
from pathlib import Path
from statistics import mean, stdev
HERE = Path(__file__).resolve().parent
sys.path[:0] = [str(HERE)] + [str(HERE.parent / d)
                              for d in ("ch21", "ch31")]
from ch21_screen_host import screen
from ch31_etf_data import Etf, NAME, W0, root
from ch35_fee_synth import cum, net

rt = root("ch35/out/ch35_perf.txt")
E = Etf(rt)
BM = {"보험사": "IEF", "증권사": "357870", "운용사": "273130",
      "연기금": "TIP", "개인": "SHY"}
R = {c: E.weekly(E.px(c)) for c in {*W0, *BM.values()}}
wk = sorted(set.intersection(*map(set, R.values())))[-53:]

def port(every=4):  # every 주마다 목표 비중으로
    w, out = dict(W0), []
    for t, k in enumerate(wk, 1):
        v = {c: w[c] * (1 + R[c][k]) for c in w}
        g = sum(v.values()); out.append(g - 1)
        w = {c: x / g for c, x in v.items()} if t % every else dict(W0)
    return out

rp = port(); pn = net(rp, 24, 52)
print(f"{len(wk)}주 {wk[0]} ~ {wk[-1]}")
print(f"비용 전 {cum(rp):+.2%}, 비용 후 {cum(pn):+.2%}")
print("벤치마크 수익, 연 초과, 추적오차, 정보비율")
for t, c in BM.items():
    b = [R[c][k] for k in wk]
    e = [x - y for x, y in zip(pn, b)]
    ex, te = mean(e) * 52, stdev(e) * 52 ** .5
    print(f"  {cum(b):+.2%} {ex:+.2%} {te:.2%} {ex / te:+.2f}"
          f" {t}({NAME.get(c, c)})")
print("재조정:", ", ".join(f"{n} {cum(net(port(k), 24, 52)):+.3%}"
      for n, k in (("매주", 1), ("13주", 13), ("안 함", 999))))

ret = {c: cum([R[c][k] for k in wk]) for c in R}
at = {c: W0[c] * (ret[c] - ret["IEF"]) for c in W0}
print("[배분 귀속]", " ".join(f"{x * 100:+.2f}" for x in at.values()))
print(f"  합 {sum(at.values()):+.2%},"
      f" 비용 전 누적 차이 {cum(rp) - ret['IEF']:+.2%}")

D = {c: E.dur(c)[0] for c in {*W0, "IEF"}}
def y3(d):  # 그날까지의 마지막 국고 3년
    return E.y3[max(x for x in E.y3 if x <= d.replace("-", ""))]
dk = y3(wk[-1]) - y3(wk[0])
print(f"[금리 효과] 국고 3년 {dk * 100:+.0f}bp, 듀레이션 차이"
      f" {sum(W0[c] * D[c] for c in W0) - D['IEF']:+.2f}년")
for tag, m in (("화면", "2025-12"), ("직전 월말", "2025-11")):
    du = E.y10["2026-11"] - E.y10[m]
    f = lambda c: -D[c] * (dk if E.is_kr(c) else du) / 100
    a, b = sum(W0[c] * f(c) for c in W0), f("IEF")
    print(f"  시작 {m}({tag}): 미국 10년 {du * 100:+.0f}bp,"
          f"\n    포트 {a:+.2%}, IEF {b:+.2%}, 차이 {a - b:+.2%}")
k = screen(rt, "P05")["kpis"]
print("[화면]", *(f"{x:+.2%}" for x in k[:4]), f"{k[4]:.2f}")
