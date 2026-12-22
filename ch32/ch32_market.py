# Q01 종목 찾기와 Q03 만기 캘린더의 숫자를 다시 센다.
import sys
from collections import Counter
from pathlib import Path
HERE = Path(__file__).resolve().parent
sys.path[:0] = [str(HERE), str(HERE.parent / "ch31")]
from ch31_etf_data import load, root

rt = root("ch32/out/ch32_market.txt")
M, K = load(rt, "fi_market_map"), load(rt, "fi_krx")
kinds = {}  # ISIN → 실린 종류
info, raw = {}, 0
for kind, P in M["products"].items():
    for r in P["rows"]:
        raw += r["bal"] / 1e12 * (r["ccy"] == "KRW")
        kinds.setdefault(r["isin"], []).append(kind)
        info[r["isin"]] = r
krw = [r for r in info.values() if r["ccy"] == "KRW"]
bal = sum(r["bal"] for r in krw) / 1e12
whole = sum(x["bal"] for x in M["kinds"].values()) / 1e12
trd = K["trd"]["isin"]
n = sum((trd.get(i) or [0])[0] > 0 for i in info)
print(f"{sum(map(len, kinds.values()))}행 → {len(info)}종목,"
      f" 여러 종류에 실린 종목"
      f" {sum(len(k) > 1 for k in kinds.values())}")
print(f"원화 잔액 {bal:,.1f}조원(합치기 전 {raw:,.1f}),"
      f" 전체 {whole:,.0f}조원의 {bal / whole:.1%}")
print(f"외화채 {len(info) - len(krw)}, 체결 수익률 {n}종목")

mon = Counter()
for r in krw: mon[r["mat"][:6]] += r["bal"] / 1e12
ym = [f"{2026 + (11 + i) // 12}{(11 + i) % 12 + 1:02d}"
      for i in range(24)]
m = [mon[k] for k in ym]; top = m.index(max(m))
print(f"만기: 12개월 {sum(m[:12]):.2f}조원,"
      f" 24개월 {sum(m):.2f}조원")
print(f"가장 몰리는 달 {ym[top]} {m[top]:.2f}조원, 상위 네 달"
      f" {sum(sorted(m[:12])[-4:]) / sum(m[:12]):.0%}")
