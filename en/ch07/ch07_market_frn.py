# How the market breakeven is built; price and cap on screen A07
from ch07_host import load, screen
R, B = (dict(load("fi_tips")[k]) for k in ("DFII10", "T10YIE"))
nom = {r[0]: r[9] for r in load("fi_curves")["rows"]}
days = sorted(set(R) & set(B) & set(nom))
same = sum(round(nom[d] - R[d] - B[d], 2) == 0 for d in days)
print("Treasury 10y - real 10y = breakeven: "
      f"{same}/{len(days)} days")
d = days[-1]
m = ((1 + nom[d] / 100) / (1 + R[d] / 100) - 1) * 100
print(d, f"Treasury {nom[d]} real {R[d]} breakeven {B[d]}",
      f"by division {m:.2f}")
print("Breakeven range", min(B.values()), max(B.values()),
      "last", list(B.items())[-1])

def frn(dm, slope=0.0, cap=9.9, shock=0.0, idx=0.03, mg=0.01):
    p = 0.0                        # 2 years, 4 payments a year
    for k in range(8):
        r = min(idx + shock + slope * k / 4, cap)
        cf = (r + mg) * 25 + (100 if k == 7 else 0)
        p += cf / (1 + (idx + shock + dm) / 4) ** (k + 1)
    return p

print("Setting: screen price, cap value | Python price")
for name, o, k in [
        ("Start values", {}, {}),
        ("Discount margin 1.5%", {"dm": 1.5}, {"dm": 0.015}),
        ("Path +100bp", {"slope": 100}, {"slope": 0.01}),
        ("+Cap 3.5%", {"slope": 100, "cap": 3.5},
         {"slope": 0.01, "cap": 0.035}),
        ("+Volatility 50%", {"slope": 100, "cap": 3.5, "vol": 50},
         {"slope": 0.01, "cap": 0.035})]:
    s = screen("A07", **o)[0]
    py = frn(**{"dm": 0.01, **k})
    print(f"{name}: {s['price']}, {s['capv']} | {py:.3f}")
print(f"Price after a +200bp rate shock {frn(0.01, shock=0.02):.3f}")
