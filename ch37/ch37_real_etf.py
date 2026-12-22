"""37장: ETF 일별 가격으로 실제 추적오차를 잰다."""
import json, math, os, sys, statistics as st
from itertools import product
from pathlib import Path
R = os.environ.get("AIPORT_ROOT")
if not R:
    print("AIPORT_ROOT 가 없습니다. ch37/out/ 을 읽으세요.")
    sys.exit(2)
E = json.loads((Path(R) / "site/data/fi_etf_stats.json")
               .read_text(encoding="utf-8"))["data"]
B = ["SHY", "IEF", "TLT", "LQD", "MBB"]
px = {s: dict(E[s]) for s in ["AGG", "BND", *B]}
days = sorted(set.intersection(*map(set, px.values())))
r = {s: [p[b] / p[a] - 1 for a, b in zip(days, days[1:])]
     for s, p in px.items()}
n = len(days) - 1; h = n // 2
# AGG 와의 차이 수익률
D = {s: [x - y for x, y in zip(v, r["AGG"])]
     for s, v in r.items()}

def te(w, a, b):
    d = [sum(x * D[s][i] for s, x in w.items())
         for i in range(a, b)]
    return st.stdev(d) * math.sqrt(252) * 100

# 앞 절반의 공분산으로 5% 격자에서 가장 작은 비중을 찾는다
C = [[st.covariance(D[a][:h], D[b][:h]) for b in B]
     for a in B]
def var(w):
    return sum(C[i][j] * w[i] * w[j]
               for i in range(5) for j in range(5))
best = min(((*a, 20 - sum(a)) for a in product(range(21),
            repeat=4) if sum(a) <= 20), key=var)
opt = {s: x / 20 for s, x in zip(B, best)}
print(f"일 수익률 {n}개, {days[0]}~{days[-1]}")
print("고른 비중:",
      " ".join(f"{s} {x:.0%}" for s, x in opt.items()))
print(f"연 추적오차(%): 앞 {h}일 / 뒤 {n - h}일 / 전체")
for k, w in (("BND 하나", {"BND": 1}),
             ("IEF 하나", {"IEF": 1}),
             ("다섯 같은 비중", {s: 0.2 for s in B}),
             ("고른 비중", opt)):
    print(f"  {k}: {te(w, 0, h):.2f} / {te(w, h, n):.2f}"
          f" / {te(w, 0, n):.2f}")
