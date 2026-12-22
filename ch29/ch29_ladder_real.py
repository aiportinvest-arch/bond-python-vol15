"""29장 실제 국채 사다리(D01)를 자료 파일에서 다시 고르고 수익률·듀레이션·충격 손익을 구한다."""
import json, math, os, sys
from pathlib import Path

if not os.environ.get("AIPORT_ROOT"):
    print("사이트 소스가 없으면 ch29/out/ 의 출력 파일을 읽으면 된다.")
    sys.exit(2)
DATA = Path(os.environ["AIPORT_ROOT"]) / "site/data"
load = lambda f: json.loads((DATA / f).read_text(encoding="utf-8"))["data"]
MM, KX, SK = load("fi_market_map.json"), load("fi_krx.json"), load("fi_spread_kr.json")["series"]
day = max(KX["kts"])
PTS = [(0.25, SK["cd"][-1][1])] + [(int(m), KX["kts"][day][m]) for m in ("2", "3", "5", "10", "20", "30")]


def curve(m):
    if m <= PTS[0][0]:
        return PTS[0][1]
    for (a, ya), (b, yb) in zip(PTS, PTS[1:]):
        if m <= b:
            return ya + (yb - ya) * (m - a) / (b - a)
    return PTS[-1][1]


def bond_frac(c, y, T, f):
    n = max(1, math.ceil(T * f - 1e-9))
    ts = [T - k / f for k in range(n - 1, -1, -1) if T - k / f > 1e-12]
    cf = [c / f + (i == len(ts) - 1) for i in range(len(ts))]
    pv = [x / (1 + y / f) ** (t * f) for x, t in zip(cf, ts)]
    md = sum(t * p for t, p in zip(ts, pv)) / sum(pv) / (1 + y / f)
    cx = sum(p * t * (t + 1 / f) for t, p in zip(ts, pv)) / (1 + y / f) ** 2 / sum(pv)
    return md, cx


BONDS = []
for r in MM["products"]["gov"]["rows"]:
    if r["yrs"] < 0.3 or r.get("cpn") is None or not r.get("mat"):
        continue
    c, t = curve(r["yrs"]), KX["trd"]["isin"].get(r["isin"])
    y = t[0] if t else None
    est = y is None or y < 0.3 or abs(y - c) > 0.6      # 곡선에서 0.6%p 넘게 벗어난 체결은 버린다
    y = c if est else y
    f = 4 if "3" in (r.get("int") or "") else 2 if "6" in (r.get("int") or "") else 1
    md, cx = bond_frac(r["cpn"] / 100, y / 100, max(r["yrs"], 1 / f), f)
    BONDS.append(dict(r, y=y, est=est, md=md, cx=cx))


def near(t, used):
    return min((b for b in BONDS if b["isin"] not in used), key=lambda b: (abs(b["yrs"] - t) + 0.15 * b["est"], -b["bal"]))


def report(name, legs):
    s = lambda k: sum(w * b[k] for b, w in legs)
    pl = lambda bp: -s("md") * bp / 1e4 + 0.5 * s("cx") * (bp / 1e4) ** 2
    print(f"{name:<9} 수익률 {s('y'):.3f}%  듀레이션 {s('md'):.2f}  볼록성 {s('cx'):.1f}  +100bp {pl(100):.2%}  +200bp {pl(200):.2%}")


print(f"곡선 기준일 {day}, 후보 국채 {len(BONDS)}종목(체결 수익률 사용 {sum(not b['est'] for b in BONDS)}종목)")
used, lad = set(), []
for t in range(1, 6):
    b = near(t, used)
    used.add(b["isin"])
    lad.append((b, 0.2))
    print(f"  {t}년 자리: 만기 {b['mat'][:4]}-{b['mat'][4:6]}  쿠폰 {b['cpn']:.3f}%  수익률 {b['y']:.3f}%  듀레이션 {b['md']:.2f}")
report("사다리", lad)
s = near(1, set())
g = near(5, {s["isin"]})
wl = (3 - s["md"]) / (g["md"] - s["md"])
report(f"바벨({wl:.0%})", [(s, 1 - wl), (g, wl)])
report("불릿", [(min(BONDS, key=lambda b: abs(b["md"] - 3) + 0.3 * b["est"]), 1.0)])
