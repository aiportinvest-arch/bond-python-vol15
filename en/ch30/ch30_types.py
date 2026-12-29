"""Chapter 30 cases by type (P06): regression duration and five shocks."""
import json, os, sys
from pathlib import Path

if not os.environ.get("AIPORT_ROOT"):
    print("Without the site source, "
          "read the output files in ch30/out/.")
    sys.exit(2)
DATA = Path(os.environ["AIPORT_ROOT"]) / "site/data"
load = lambda f: json.loads((DATA / f).read_text("utf-8"))["data"]
ETF, LONG = load("fi_etf_stats.json"), load("fi_curves.json")["long"]
i10 = 1 + LONG["tenors"].index("10Y")
Y10 = {r[0][:7]: r[i10] for r in LONG["rows"]}
TYPES = {"Insurer": dict(IEF=30, TLT=25, LQD=30, AGG=15),
         "Securities firm": dict(SHY=40, IEF=20, HYG=20, LQD=20),
         "Asset manager": dict(AGG=60, LQD=15, HYG=10, TIP=10,
                               IEF=5),
         "Pension": dict(IEF=25, TLT=15, TIP=20, LQD=20,
                         EMB=10, AGG=10)}
MAT = dict(SHY=2, IEF=8, TLT=25, AGG=7,  # typical maturity (assumed)
           LQD=9, HYG=4, TIP=7, EMB=8)

def eff_dur(sym):   # monthly return = a - D x yield change, 36 months
    me = {d[:7]: p for d, p in ETF[sym]}
    ms = sorted(me)[-37:]
    x = [(Y10[b] - Y10[a]) / 100 for a, b in zip(ms, ms[1:])]
    y = [me[b] / me[a] - 1 for a, b in zip(ms, ms[1:])]
    mx, my = sum(x) / len(x), sum(y) / len(y)
    sxy = sum((a - mx) * (b - my) for a, b in zip(x, y))
    sxx = sum((a - mx) ** 2 for a in x)
    syy = sum((b - my) ** 2 for b in y)
    return -sxy / sxx, sxy ** 2 / sxx / syy

D = {s: eff_dur(s) for s in MAT}
print("Effective duration (R-squared)")
for i, (s, (d, r2)) in enumerate(D.items()):
    print(f"{s} {d:5.2f} ({r2:.0%})", end="\n" if i % 3 == 2 else "  ")
SCN = {"+100bp": lambda s: 100, "-100bp": lambda s: -100,
       "Flat": lambda s: 50 - 100 * MAT[s] / 30,
       "Steep": lambda s: 100 * MAT[s] / 30 - 50,
       "Spread": lambda s: 100 * (s in ("LQD", "HYG", "EMB"))}
print("\n\nType             Dur. ", " ".join(f"{k:>6}" for k in SCN))
for t, port in TYPES.items():
    dur = sum(w / 100 * D[s][0] for s, w in port.items())
    pl = [-sum(w * D[s][0] * f(s) for s, w in port.items())
          / 1e6 for f in SCN.values()]
    print(f"{t:<15}  {dur:.2f} ", " ".join(f"{x:+.2%}" for x in pl))
