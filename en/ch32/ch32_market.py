# Recount the numbers in Q01 (bond finder) and Q03 (maturity calendar).
import sys
from collections import Counter
from pathlib import Path
HERE = Path(__file__).resolve().parent
sys.path[:0] = [str(HERE), str(HERE.parent / "ch31")]
from ch31_etf_data import load, root

rt = root("ch32/out/ch32_market.txt")
M, K = load(rt, "fi_market_map"), load(rt, "fi_krx")
kinds = {}  # ISIN → kinds it is listed under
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
print(f"{sum(map(len, kinds.values()))} rows → {len(info)} issues,"
      f" issues listed under several kinds:"
      f" {sum(len(k) > 1 for k in kinds.values())}")
print(f"KRW bonds outstanding: KRW {bal:,.1f} trillion"
      f" (before merging {raw:,.1f}),\n"
      f"  share of the KRW {whole:,.0f} trillion total:"
      f" {bal / whole:.1%}")
print(f"Foreign-currency bonds {len(info) - len(krw)},"
      f" issues with a traded yield {n}")

mon = Counter()
for r in krw: mon[r["mat"][:6]] += r["bal"] / 1e12
ym = [f"{2026 + (11 + i) // 12}{(11 + i) % 12 + 1:02d}"
      for i in range(24)]
m = [mon[k] for k in ym]; top = m.index(max(m))
print(f"Maturing: 12 months KRW {sum(m[:12]):.2f} trillion,"
      f" 24 months KRW {sum(m):.2f} trillion")
print(f"Peak month {ym[top]} KRW {m[top]:.2f} trillion,"
      f" top four months' share of 12 months"
      f" {sum(sorted(m[:12])[-4:]) / sum(m[:12]):.0%}")
