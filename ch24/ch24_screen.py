# C03(등급 이동)과 Q12(여러 해 부도확률) 화면 파일을 등급별로 돌린다
import json, sys
from pathlib import Path
HERE = Path(__file__).resolve().parent
sys.path[:0] = [str(HERE), str(HERE.parent / "ch21")]
from ch21_screen_host import root, screen

ROOT = root("ch24_screen")
num = lambda s: float(str(s).replace("<b>", "").replace("</b>", "").strip(" %"))

def row(label, **over):
    r = screen(ROOT, "C03", **over)
    n = r["note"].get("so1") or r["note"]["so1n"]
    k = r["kpis"]
    print(f"  {label:8} {num(n['m']):7.2%} {num(n['mig']):7.2%} "
          f"{num(n['q99']):7.2%} | {k[0]:6.2%} {k[1]:7.2%} {k[4]:5.2f}")

print("[1] 몬테카를로 평균·이동 몫·하위 1% | 행렬 PD·최악 부도율·VaR")
for g in ("AAA", "A", "BBB", "BB", "B", "CCC"):
    row(g, g=g)
row("상관 1%", rho=1)
row("상관 30%", rho=30)
row("PD 0.17%", pd=0.17)
print("[2] 임계값 표와 시험 T43~T46")
f = ROOT / "site" / "data" / "fi_tests.json"
T = {t["id"]: t["got"] for t in json.loads(f.read_text(encoding="utf-8"))["results"]}
for g, j, t in (("AAA", 1, "T43"), ("AAA", 2, "T44"),
                ("BBB", 1, "T45"), ("BBB", 7, "T46")):
    s = screen(ROOT, "C03", g=g)["table"][0][j]
    print(f"  {g} | {s[0]:3} 화면 {s[2]:+.4f}  {t} {T[t]:+.4f}")
print("[3] Q12: 5년 누적 부도 / 유지 / 상향 / 하향 (%)")
for g in ("A", "BBB", "BB", "B"):
    k = screen(ROOT, "Q12", g=g)["kpis"]
    print(f"  {g:3}", *(f"{num(x):6.2f}" for x in [k[0], k[2], *k[3].split("/")]))
