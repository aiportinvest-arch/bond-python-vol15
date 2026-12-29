# ch14_screen.py — runs the A20 screen file with node, then recounts
# day by day how participation moved with actual KTB yields.
import json, math, sys
from pathlib import Path
from statistics import median

HERE = Path(__file__).resolve().parent
sys.path[:0] = [str(HERE), str(HERE.parent / "ch11")]
from ch11_screen import root, screen

ROOT = root("ch14/out/ch14_screen.txt")
from ch14_elb_synth import N, calc

base = screen(ROOT, "A20")
print("[1] Initial values:", " / ".join(x for _, x in base["kpis"]))
for name, inp in {"Volatility 40%": dict(vol=40),
                  "Rate 3%": dict(r=3),
                  "Rate 0%": dict(r=0)}.items():
    print(f"    {name}: participation",
          screen(ROOT, "A20", **inp)["kpis"][2][1])
print("[2] Panel 05: final index / redemption / ELB annual return"
      " / KTB")
for row in base["tables"][0]:
    print("   ", " / ".join(row))
load = lambda f: json.loads((ROOT / "site" / "data" / f)
                            .read_text(encoding="utf-8"))["data"]
K = load("fi_krx.json")["kts"]
days = [d for d in sorted(K) if K[d].get("3") is not None]
part = lambda y, v=0.2: calc(math.log(1 + y / 100), v)[3]
hist = [(part(K[d]["3"]), K[d]["3"], d) for d in days]
print(f"[3] KTB 3y {days[0]} ~ {days[-1]}, {len(days)} trading days")
for name, h in (("low", min(hist)), ("high", max(hist)),
                ("last", hist[-1])):
    print(f"    Participation {name:<4} {h[0]:.1%}"
          f" (yield {h[1]:.3f}%, {h[2]})")
print(f"    Participation median {median(h[0] for h in hist):.1%}")
p, y, _ = hist[-1]
kr = (1 + y / 100) ** 3 - 1
be = 100 + 100 * kr / p
d2 = ((math.log(100 / be) + 3 * math.log(1 + y / 100) - 0.06)
      / (0.2 * math.sqrt(3)))   # 0.06 = 0.2² / 2 × 3
print(f"[4] Last day: KTB 3y total return {kr:.2%}, break-even"
      f" {be:.1f}%,\n    probability of exceeding it {N(d2):.1%}")
print("    By volatility:", "  ".join(
    f"{v}% {part(y, v / 100):.0%}" for v in (15, 20, 25, 30, 40)))
print("[5] First sentence on the screen (1y maturity):")
# keep the text up to the closing parenthesis after the date
print("   ", screen(ROOT, "A20", T=1)["so"][0].split(")")[0] + ")")
it = load("fi_els.json")["items"][0]
v = {k: int(it[k + "IssuRema"]) for k in ("els", "dls", "elb", "dlb")}
print(f"[6] KSD outstanding balance: ELB {v['elb']:,},"
      f" {v['elb'] / sum(v.values()):.1%} of the four types")
