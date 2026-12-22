"""36장: 미국 국채 곡선의 실제 변화를 만기별로 넣어 본다."""
import json, os, sys
from math import exp
from pathlib import Path
R = os.environ.get("AIPORT_ROOT")
if not R:
    print("AIPORT_ROOT 가 없습니다. ch36/out/ 을 읽으세요.")
    sys.exit(2)
C = json.loads((Path(R) / "site/data/fi_curves.json")
               .read_text(encoding="utf-8"))["data"]
L0 = 100 * exp(-0.2)
f = lambda d, T: L0 * exp(-d * T)

def study(rows, step, name):
    par, act, sho, info = [], [], [], []
    for a, b in zip(rows, rows[step:]):
        p = [(a[i], b[i]) for i in (5, 7, 9)]
        if any(None in x for x in p): continue
        d2, d5, d10 = ((y - x) / 100 for x, y in p)
        port = lambda s, l: (0.625 * f(s, 2)
                             + 0.375 * f(l, 10))
        par.append(port(d5, d5) - f(d5, 5))    # 화면의 방식
        act.append(port(d2, d10) - f(d5, 5))   # 만기별 실제
        sho.append(f(d2, 2) - f(d5, 5))        # 짧은 자산만
        info.append((a[0], b[0], d2, d5, d10))
    n = len(act); neg = sum(x < 0 for x in act) / n
    print(f"[{name}] {rows[0][0]}~{rows[-1][0]}, {n}개")
    for k, v in (("평행 가정", par), ("만기별 실제", act),
                 ("짧은 자산만", sho)):
        print(f"  {k}: {min(v):+.4f} ~ {max(v):+.4f}")
    a, b, *d = info[act.index(min(act))]
    print(f"  만기별 실제가 마이너스인 창 {neg:.0%}")
    print(f"  가장 나쁜 창 {a}→{b}\n   ",
          " ".join(f"{x * 1e4:+.0f}bp" for x in d))

study(C["rows"], 63, "63거래일")
study(C["long"]["rows"], 3, "월말 3개월")
