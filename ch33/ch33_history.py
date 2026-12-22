# 미국 5년 국채의 실제 곡선에 dec 를 대어 3개월 구간을 센다.
# 스프레드 변화 0, 기울기 = (5년 − 3년) ÷ 2, 음수면 0.
import sys
from pathlib import Path
from statistics import mean, stdev
HERE = Path(__file__).resolve().parent
sys.path[:0] = [str(HERE)] + [str(HERE.parent / d)
                              for d in ("ch21", "ch31")]
from ch21_screen_host import screen
from ch31_etf_data import load, root
from ch33_split_synth import dec

rt = root("ch33/out/ch33_history.txt")
C = load(rt, "fi_curves")
i3, i5 = (1 + C["tenors"].index(k) for k in ("3Y", "5Y"))

def windows(rows, step, floor=0):
    out = []
    for a, b in zip(rows, rows[step:]):
        if None in (a[i3], a[i5], b[i5]): continue
        dy, sl = (b[i5] - a[i5]) * 100, (a[i5] - a[i3]) / 200
        p, s, t = dec(a[i5] / 100, dy, 0, max(floor, sl))
        out.append(dict(d0=a[0], d1=b[0], y=a[i5], dy=dy, sl=sl,
                        cr=p["캐리"] + p["롤다운"], rt=p["금리"],
                        tot=t))
    return out

avg = lambda w, k: mean(x[k] for x in w)
neg = lambda w: sum(x["tot"] < 0 for x in w) / len(w)
for nm, rows, step in (("일별 63거래일", C["rows"], 63),
                       ("월말 3개월", C["long"]["rows"], 3)):
    w = windows(rows, step); lo = min(w, key=lambda x: x["tot"])
    print(f"[{nm}] {len(w)}구간 {w[0]['d0']} ~ {w[-1]['d1']}")
    print(f"  평균 캐리+롤다운 {avg(w, 'cr'):+.2%},"
          f" 금리 {avg(w, 'rt'):+.2%}, 마이너스 {neg(w):.1%}")
    print(f"  금리 변화 표준편차 {stdev(x['dy'] for x in w):.0f}bp,"
          f" 최저 {lo['d0'][:7]} {lo['tot']:+.2%} ({lo['dy']:+.0f}bp)")

L = windows(C["long"]["rows"], 3)
print("[시작 수익률별] 구간 수, 캐리+롤다운, 마이너스, 최저")
for a, b in ((0, 1), (1, 3), (3, 5), (5, 10)):
    g = [x for x in L if a <= x["y"] < b]
    print(f"  {a}~{b}% {len(g):4d} {avg(g, 'cr'):+.2%} {neg(g):.0%}"
          f" {min(x['tot'] for x in g):+.2%}")
inv = [[x for x in windows(C["long"]["rows"], 3, f)
        if x["sl"] < 0] for f in (0, -1)]
print(f"[역전 {len(inv[0])}구간] 캐리+롤다운: 화면"
      f" {avg(inv[0], 'cr'):+.2%}, 기울기 그대로 {avg(inv[1], 'cr'):+.2%}")
o = screen(rt, "D03")
print("[화면 D03]", " ".join(f"{x:+.3%}" for x in o["kpis"]))
for r in o["table"][0][1:]:
    print(f"  {r[1]} {r[3]:+.0f}bp {r[4]:+.2%} {r[5]:+.2%}"
          f" {r[6]['v']:+.2%} {r[0]}")
