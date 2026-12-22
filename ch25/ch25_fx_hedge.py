# 실제 환율·금리 자료로 C05 를 다시 계산하고, C04 의 '일변동 5bp' 를 확인한다
import json, math, sys
from pathlib import Path
from statistics import stdev
HERE = Path(__file__).resolve().parent
sys.path[:0] = [str(HERE), str(HERE.parent / "ch21")]
from ch21_screen_host import root, screen

ROOT = root("ch25_fx_hedge")

def load(name):
    f = ROOT / "site" / "data" / f"{name}.json"
    return json.loads(f.read_text(encoding="utf-8"))["data"]

PX, SP = load("fi_etf_stats"), load("fi_spread_kr")["series"]
B, C, USD = 0.06, -0.20, dict(PX["KRW=X"])      # 채권 변동성, 채권-환율 상관
RATE = {"달러": list(USD.values()),
        "유로": [x * USD[d] for d, x in PX["EURUSD=X"] if d in USD],
        "엔": [USD[d] / x for d, x in PX["JPY=X"] if d in USD]}

def total_vol(h, fx):
    u = (1 - h) * fx
    return math.sqrt(B * B + u * u + 2 * C * B * u)

def fx_vol(p):
    return stdev(b / a - 1 for a, b in zip(p, p[1:])) * math.sqrt(252)

p = RATE["달러"][-501:]
fx, m1 = fx_vol(p), [b / a - 1 for a, b in zip(p, p[21:])]
mv = min(1, max(0, 1 + C * B / fx))
cd, sofr = SP["cd"][-1][1], load("fi_sofr")["rows"][-1][1]
cost = round((cd - sofr) / 0.05) * 0.05 / 100
print(f"[1] CD {cd:.2f}% - SOFR {sofr:.2f}% → 헤지 손익 연 {cost:.2%}")
print("[2] 헤지 비율 / 최악의 달 / 하위 5% / 최고의 달 / 총 변동성")
for h in (0, 0.5, mv, 1):
    a = sorted((1 - h) * x + cost * h / 12 for x in m1)
    print(f"  {h:4.0%} {a[0]:+.2%} {a[int(0.05 * len(a))]:+.2%} {a[-1]:+.2%}"
          f" {total_vol(h, fx):.2%}")
k = screen(ROOT, "C05")["kpis"]
mine = (fx, total_vol(0.5, fx), mv, cost / 2)
print("화면:", ", ".join(f"{x:.2%}" for x in k),
      f"| 최대 차이 {max(abs(a - b) for a, b in zip(mine, k)):.0e}")
print("[3] 환 변동성:", ", ".join(f"{n} {fx_vol(q[-501:]):.2%}" for n, q in RATE.items()))
print("    상관별 최소 변동성 헤지:", ", ".join(
    f"{c:+.0%} → {min(1, 1 + c * B / fx):.0%}" for c in (-.6, -.4, -.2, 0, .2)))
print("[4] 최근 250일 금리 하루 변화의 표준편차")
for n, y in (("국고채 3년", [x for _, x in SP["ktb3"]]),
             ("미국 5년", [r[7] for r in load("fi_curves")["rows"]])):
    y = y[-251:]
    print(f"  {n} {stdev(b - a for a, b in zip(y, y[1:])) * 100:.1f}bp")
