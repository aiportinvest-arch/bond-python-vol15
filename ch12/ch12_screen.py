# ch12_screen.py — A17 화면 파일을 node 로 돌려 파이썬 식과 맞추고,
# 화면의 '과거' 문장에 쓰인 실제 스프레드 자료를 다시 센다.
import json, sys
from pathlib import Path
from statistics import median

HERE = Path(__file__).resolve().parent
sys.path[:0] = [str(HERE), str(HERE.parent / "ch11")]
from ch11_screen import root, screen

ROOT = root("ch12/out/ch12_screen.txt")
load = lambda f: json.loads((ROOT / "site" / "data" / f)
                            .read_text(encoding="utf-8"))["data"]
base = screen(ROOT, "A17")
print("[1] 04 칸: 담보비율 / 회수율 / 스프레드 / 가격 / 손실")
for row in base["tables"][0]:
    print("   ", " / ".join(row))
print("[2] 입력 바꾸기: 회수율 / 스프레드 / 무담보 / 가격")
for name, inp in {
        "담보 80%": dict(oc=80),
        "담보 50%·일반 회수율 20%": dict(oc=50, ri=20),
        "담보 80%·위험률 8%": dict(oc=80, lam=8),
        "담보 80%·만기 10년": dict(oc=80, T=10)}.items():
    k = [x for _, x in screen(ROOT, "A17", **inp)["kpis"]]
    print(f"    {name}: " + " / ".join(k))
s = {k: {r[0]: r[1] for r in v} for k, v
     in load("fi_spread_kr.json")["series"].items()}
days = sorted(set(s["aa"]) & set(s["bbb"]) & set(s["ktb3"]))
print(f"[3] 3년 스프레드(bp) {days[0]} ~ {days[-1]},"
      f" {len(days)}영업일\n    최소 / 중앙 / 최대 / 마지막")
for name, a, b in (("AA- − 국고", "aa", "ktb3"),
                   ("BBB- − 국고", "bbb", "ktb3"),
                   ("BBB- − AA-", "bbb", "aa")):
    g = [(s[a][d] - s[b][d]) * 100 for d in days]
    print(f"    {name}: {min(g):.1f} / {median(g):.1f}"
          f" / {max(g):.1f} / {g[-1]:.1f}")
M = load("fi_market_map.json")
C = M["products"]["covered"]
cp = sorted(r["cpn"] for r in C["rows"])
yr = sorted(r["yrs"] for r in C["rows"])
bal = sum(r["bal"] for r in C["rows"]) / 1e12
print(f"[4] 상품 지도({M['asof']}): 커버드본드 {C['n']}종목,"
      f" 잔액 {bal:.2f}조원\n    표면금리 {cp[0]:.2f}~{cp[-1]:.2f}%,"
      f" 남은 만기 {yr[0]:.1f}~{yr[-1]:.1f}년")
