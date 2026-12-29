# Run screen A05, then recheck the FX sample and each short rate
from ch06_host import load, screen
px, ec, jg = load("fi_etf_stats"), load("fi_ecb"), load("fi_jgb")
loc = {"USD": load("fi_curves")["rows"][-1][9],
       "EUR": ec["yc"]["10Y"][-1][1],
       "JPY": jg["rows"][-1][1 + jg["tenors"].index("10Y")]}
for c in ("USD", "EUR", "JPY"):
    k = screen("A05", ccy=c)[0]
    print(c, "Local", k["loc"], "Hedge", k["hc"], "Total", k["tot"])

won, eur, yen = (dict(px[k]) for k in ("KRW=X", "EURUSD=X", "JPY=X"))
fx = {"USD": list(won.values()),
      "EUR": [won[d] * eur[d] for d in won if d in eur],
      "JPY": [won[d] / yen[d] for d in won if d in yen]}
print("Windows with a 250-trading-day FX change above -1.55%")
for c, s in fx.items():
    ch = [s[i] / s[i - 250] - 1 for i in range(250, len(s))]
    hit = sum(z > -0.0155 for z in ch) / len(ch)
    print(c, f"{min(ch):+.1%} to {max(ch):+.1%}, {hit:.0%},",
          f"overlapping windows {len(ch)},",
          f"non-overlapping {(len(s) - 1) // 250}")

print("With each currency's own short rate (basis -40bp for all)")
own = {"USD": 3.95, "EUR": ec["estr"][-1][1], "JPY": jg["rows"][-1][1]}
for c, r in own.items():
    h = 2.80 - 0.40 - r
    print(c, f"{r}% → Hedge {h:+.3f}%, Total {loc[c] + h:.2f}%")
