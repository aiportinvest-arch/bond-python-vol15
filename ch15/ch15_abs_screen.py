# ch15_abs_screen.py — A22·A23 화면 파일을 node 로 돌리고, 워터폴을
# 다시 쓰고, 실제 ETF 가격으로 층별 흔들림을 잰다.
import json, sys
from pathlib import Path

HERE = Path(__file__).resolve().parent
sys.path[:0] = [str(HERE), str(HERE.parent / "ch11")]
from ch11_screen import root, screen

ROOT = root("ch15/out/ch15_abs_screen.txt")
load = lambda f: json.loads((ROOT / "site" / "data" / f)
                            .read_text(encoding="utf-8"))["data"]
kpi = lambda sid, **o: " / ".join(
    x for _, x in screen(ROOT, sid, **o)["kpis"])
print("[1] A22 처음 값:", kpi("A22"))

def waterfall(loss, tr):             # fi-engine.js:368
    out, rem = [], loss
    for w in reversed(tr):           # 뒤(에쿼티)부터 채운다
        out.append(min(rem, w))
        rem -= out[-1]
    return out[::-1]

print("[2] 풀 손실: 에쿼티 / 메자닌 / 선순위 (손실액 %p, 손실률)")
W = [0.80, 0.15, 0.05]
for loss in (0.03, 0.12, 0.17, 0.30):
    a = waterfall(loss, W)
    print(f"    {loss:4.0%}: " + " / ".join(
        f"{x * 100:.1f}({x / w:.1%})"
        for x, w in zip(a[::-1], W[::-1])))
print("[3] A23: 에쿼티 / 메자닌 / 선순위 / PF 기대손실")
for name, inp in {
        "처음 값": {}, "초과 스프레드 5%": dict(xs=5),
        "메자닌 5%": dict(mz=5), "PF 켜기": dict(pf=True),
        "선순위 90%·메자닌 30%": dict(sr=90, mz=30)}.items():
    print(f"    {name}: " + kpi("A23", **inp))
E = load("fi_etf_stats.json")
print("[4] 공개 시세 ETF: 기간 수익 / 최대 낙폭 / 바닥 날짜")
for k in ("JAAA", "CLOZ", "MBB", "AGG"):
    pk, low = 0.0, (0.0, "")
    for r in E[k]:
        pk = max(pk, r[1])
        low = min(low, (r[1] / pk - 1, r[0]))
    print(f"    {k}: {E[k][-1][1] / E[k][0][1] - 1:+.1%}"
          f" / {low[0]:.2%} / {low[1]}")
print(f"    표본 {E['JAAA'][0][0]} ~ {E['JAAA'][-1][0]},"
      f" {len(E['JAAA'])}거래일")
q = [a[1] / b[1] for a, b in zip(E["MBB"], E["AGG"])]
rel = [y / x - 1 for x, y in zip(q, q[60:])]
print(f"    MBB/AGG 60거래일 상대 수익"
      f" {min(rel):+.2%} ~ {max(rel):+.2%}")
