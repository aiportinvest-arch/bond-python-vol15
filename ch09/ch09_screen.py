# 화면 A10 을 실행해 ch09_tree_synth.py 의 격자와 맞춘다
from math import exp
from ch09_host import load, screen
from ch09_tree_synth import cb_tree

print("설정: 화면 이론가, 채권, 옵션 | 파이썬 이론가")
for name, o, k in [
        ("처음 값", {}, {}),
        ("60단계", {"n": 60}, {"n": 60}),
        ("위험률 5%", {"lam": 5}, {"lam": 0.05}),
        ("풋 105", {"put": 105}, {"put": 105}),
        ("리픽싱 70%, 주가 35", {"refix": 70, "S0": 35},
         {"refix": 0.7, "S0": 35}),
        ("3년, 쿠폰 2%", {"T": 3, "c": 2}, {"T": 3})]:
    s = screen("A10", **o)[0]
    cpn = sum(2 * exp(-0.06 * t) for t in (1, 2, 3)) if "c" in o else 0
    py = cb_tree(**k)[0] + cpn     # 쿠폰 현재가치는 밖에서 더한다
    print(f"{name}: {s['cb']}, {s['bf']}, {s['ov']} | {py:.3f}")

x = [r[1] for r in load("fi_etf_stats")["CWB"]]
y = [x[i] / x[i - 250] - 1 for i in range(250, len(x))]
q = [x[i] / x[i - 60] - 1 for i in range(60, len(x))]
print(f"CWB {len(x)}거래일: 250일 {min(y):+.1%}~{max(y):+.1%},",
      f"60일 최저 {min(q):+.1%}")
print("공시 건수", load("fi_mezz")["counts_page1"])
print("CB 종목", load("fi_market_map")["mezz"]["CB"])
