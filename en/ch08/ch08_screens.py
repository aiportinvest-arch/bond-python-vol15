# Run four screens, then count spread samples and issues
from ch08_host import load, screen
for sid, name, o in [
        ("A08", "start values", {}),
        ("A08", "coupon deferral 50%", {"pd": 50}),
        ("A09", "start values", {}), ("A15", "start values", {}),
        ("A15", "CET1 11%", {"tg": "cet1"}),
        ("A15", "CET1 7%", {"tg": "cet1", "cet": 7}),
        ("A16", "start values", {})]:
    k = screen(sid, **o)[0]
    print(sid, name + ":", *(f"{a}={b}" for a, b in k.items()))
print("A16 excess P&L by realized hazard rate:",
      "senior | sub | perp | CoCo")
for row in screen("A16")[1]:
    print("  ", " | ".join(row))

s = load("fi_spread_kr")["series"]
k3 = dict(s["ktb3"])
x = [(v - k3[d]) * 100 for d, v in s["bbb"] if v and k3.get(d)]
ch = [x[i] - x[i - 60] for i in range(60, len(x))]
print(f"BBB- spread, {len(x)} days: {min(x):.0f}~{max(x):.0f}bp,",
      f"max 60-day widening {max(ch):.0f}bp,",
      f"windows that widened {sum(c > 0 for c in ch) / len(ch):.0%}")
mm = load("fi_market_map")
# Korean JSON keys: words found in issue names
PERP = "\uc2e0\uc885"          # "sinjong": perpetual hybrid
COCO = "\uc870\uac74\ubd80"    # "jogeonbu": contingent (CoCo)
print("Issue names with perp", mm["names"][PERP],
      "contingent", mm["names"][COCO])
