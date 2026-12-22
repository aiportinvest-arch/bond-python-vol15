# ch14_screen.py — A20 화면 파일을 node 로 돌리고, 실제 국고채 금리로
# 참여율이 어떻게 움직였는지 날짜별로 다시 센다.
import json, math, sys
from pathlib import Path
from statistics import median

HERE = Path(__file__).resolve().parent
sys.path[:0] = [str(HERE), str(HERE.parent / "ch11")]
from ch11_screen import root, screen

ROOT = root("ch14/out/ch14_screen.txt")
from ch14_elb_synth import N, calc

base = screen(ROOT, "A20")
print("[1] 처음 값:", " / ".join(x for _, x in base["kpis"]))
for name, inp in {"변동성 40%": dict(vol=40), "금리 3%": dict(r=3),
                  "금리 0%": dict(r=0)}.items():
    print(f"    {name}: 참여율",
          screen(ROOT, "A20", **inp)["kpis"][2][1])
print("[2] 05 칸: 만기 지수 / 상환금 / ELB 연 수익 / 국고채")
for row in base["tables"][0]:
    print("   ", " / ".join(row))
load = lambda f: json.loads((ROOT / "site" / "data" / f)
                            .read_text(encoding="utf-8"))["data"]
K = load("fi_krx.json")["kts"]
days = [d for d in sorted(K) if K[d].get("3") is not None]
part = lambda y, v=0.2: calc(math.log(1 + y / 100), v)[3]
hist = [(part(K[d]["3"]), K[d]["3"], d) for d in days]
print(f"[3] 국고채 3년 {days[0]} ~ {days[-1]}, {len(days)}거래일")
for name, h in (("최저", min(hist)), ("최고", max(hist)),
                ("마지막", hist[-1])):
    print(f"    참여율 {name} {h[0]:.1%} (금리 {h[1]:.3f}%, {h[2]})")
print(f"    참여율 중앙값 {median(h[0] for h in hist):.1%}")
p, y, _ = hist[-1]
kr = (1 + y / 100) ** 3 - 1
be = 100 + 100 * kr / p
d2 = ((math.log(100 / be) + 3 * math.log(1 + y / 100) - 0.06)
      / (0.2 * math.sqrt(3)))   # 0.06 = 0.2² / 2 × 3
print(f"[4] 마지막 날: 국고채 3년 수익 {kr:.2%}, 손익분기"
      f" {be:.1f}%, 넘을 확률 {N(d2):.1%}")
print("    변동성별:", "  ".join(
    f"{v}% {part(y, v / 100):.0%}" for v in (15, 20, 25, 30, 40)))
print("[5] 화면의 첫 문장(만기 1년):")
print("   ", screen(ROOT, "A20", T=1)["so"][0].split(" 기준")[0])
it = load("fi_els.json")["items"][0]
v = {k: int(it[k + "IssuRema"]) for k in ("els", "dls", "elb", "dlb")}
print(f"[6] 예탁결제원 잔액: ELB {v['elb']:,}, 네 종류의"
      f" {v['elb'] / sum(v.values()):.1%}")
