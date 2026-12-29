"""Chapter 36: apply actual US Treasury curve changes by maturity."""
import json, os, sys
from math import exp
from pathlib import Path
R = os.environ.get("AIPORT_ROOT")
if not R:
    print("AIPORT_ROOT is not set. Read ch36/out/ instead.")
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
        par.append(port(d5, d5) - f(d5, 5))    # the screen's method
        act.append(port(d2, d10) - f(d5, 5))   # actual by maturity
        sho.append(f(d2, 2) - f(d5, 5))        # short asset only
        info.append((a[0], b[0], d2, d5, d10))
    n = len(act); neg = sum(x < 0 for x in act) / n
    print(f"[{name}] {rows[0][0]}~{rows[-1][0]}, {n} windows")
    for k, v in (("Parallel assumption", par),
                 ("Actual by maturity", act),
                 ("Short asset only", sho)):
        print(f"  {k}: {min(v):+.4f} ~ {max(v):+.4f}")
    a, b, *d = info[act.index(min(act))]
    print(f"  Windows with negative actual-by-maturity {neg:.0%}")
    print(f"  Worst window {a}→{b}\n   ",
          " ".join(f"{x * 1e4:+.0f}bp" for x in d))

study(C["rows"], 63, "63 trading days")
study(C["long"]["rows"], 3, "Month-end, 3 months")
