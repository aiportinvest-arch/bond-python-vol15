# 화면 A05 를 실행하고, 환율 표본과 통화별 단기금리를 다시 본다
from ch06_host import load, screen
px, ec, jg = load("fi_etf_stats"), load("fi_ecb"), load("fi_jgb")
loc = {"USD": load("fi_curves")["rows"][-1][9],
       "EUR": ec["yc"]["10Y"][-1][1],
       "JPY": jg["rows"][-1][1 + jg["tenors"].index("10Y")]}
for c in ("USD", "EUR", "JPY"):
    k = screen("A05", ccy=c)[0]
    print(c, "현지", k["loc"], "헤지", k["hc"], "합계", k["tot"])

won, eur, yen = (dict(px[k]) for k in ("KRW=X", "EURUSD=X", "JPY=X"))
fx = {"USD": list(won.values()),
      "EUR": [won[d] * eur[d] for d in won if d in eur],
      "JPY": [won[d] / yen[d] for d in won if d in yen]}
print("250거래일 환율 변화가 -1.55% 를 넘은 구간")
for c, s in fx.items():
    ch = [s[i] / s[i - 250] - 1 for i in range(250, len(s))]
    hit = sum(z > -0.0155 for z in ch) / len(ch)
    print(c, f"{min(ch):+.1%} ~ {max(ch):+.1%}, {hit:.0%},",
          f"겹치는 구간 {len(ch)}개, 안 겹치면 {(len(s) - 1) // 250}개")

print("통화마다 자기 단기금리를 넣으면(베이시스는 모두 -40bp)")
own = {"USD": 3.95, "EUR": ec["estr"][-1][1], "JPY": jg["rows"][-1][1]}
for c, r in own.items():
    h = 2.80 - 0.40 - r
    print(c, f"{r}% → 헤지 {h:+.3f}%, 합계 {loc[c] + h:.2f}%")
