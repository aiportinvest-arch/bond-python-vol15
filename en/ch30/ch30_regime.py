"""Chapter 30: rerun the regime call (P01) on actual month-end data."""
import json, os, sys
from bisect import bisect_right
from pathlib import Path

if not os.environ.get("AIPORT_ROOT"):
    print("Without the site source, "
          "read the output files in ch30/out/.")
    sys.exit(2)
DATA = Path(os.environ["AIPORT_ROOT"]) / "site/data"
load = lambda f: json.loads(
    (DATA / f).read_text("utf-8"))["data"]["long"]
CU, SK = load("fi_curves.json"), load("fi_spread_kr.json")
LG = load("fi_etf_stats.json")
i10, i2 = (1 + CU["tenors"].index(k) for k in ("10Y", "2Y"))
MS = [(r[0], r[i10], r[i2]) for r in CU["rows"]]
aa, k3 = ({d[:7]: x for d, x in SK[k]} for k in ("aa", "ktb3"))
NAMES = "①Rising ②Falling ③Flat ④Steep ⑤Spread ⑥Stable".split()

def price(sym, i):        # last weekly price up to that month-end
    k = bisect_right([d for d, _ in LG[sym]], MS[i][0])
    return LG[sym][k - 1][1] if k else None

def ret(sym, i, j):
    a, b = price(sym, i), price(sym, j)
    return b / a - 1 if a else None

def judge(i, fl=25):
    m0, m1 = MS[i][0][:7], MS[i - 3][0][:7]
    dl = (MS[i][1] - MS[i - 3][1]) * 100
    sb = (MS[i][1] - MS[i][2]) * 100
    has = m0 in aa and m1 in aa
    sd = 100 * (aa[m0] - k3[m0] - aa[m1] + k3[m1]) if has else 0
    h, f = ret("HYG", i - 3, i), ret("IEF", i - 3, i)
    rh = 0 if h is None else (1 + h) / (1 + f) - 1
    out = [dl >= 50, dl <= -50, sb <= fl, sb >= 150,
           sd >= 30 or rh <= -0.05]
    return out + [not any(out)], (dl, sb, sd, rh * 100)

last = len(MS) - 1
FS = [judge(i)[0] for i in range(3, last + 1)]
val = judge(last)[1]
print(MS[-1][0], "10y {:+.0f}bp, slope {:+.0f}bp, "
      "AA- {:+.0f}bp, HYG/IEF {:+.1f}%".format(*val))
print(f"{len(FS)} months, in several regimes: "
      f"{sum(sum(f) > 1 for f in FS)}")
print("Regime months | IEF next 3 months: mean / worst / up (n)")
for r, name in enumerate(NAMES):
    xs = [ret("IEF", i, i + 3) for i, f in enumerate(FS, 3)
          if f[r] and i + 3 <= last and price("IEF", i)]
    n, up = len(xs), sum(x > 0 for x in xs)
    print(f"{name:<8}", f"{sum(f[r] for f in FS):>3}",
          f"| {sum(xs) / n:+.1%}"
          f" / {min(xs):+.1%} / {up / n:.0%} ({n})")
runs = sum(f[2] and not (j and FS[j - 1][2])
           for j, f in enumerate(FS))
print(f"③ counted as unbroken runs: {runs}")
for k in (0, 24, 25, 50):
    n = sum(judge(i, k)[0][2] for i in range(3, last + 1))
    print(f"Slope cutoff {k:>2}bp: ③ {n:>3} months, now",
          "③" if judge(last, k)[0][2] else "⑥")
