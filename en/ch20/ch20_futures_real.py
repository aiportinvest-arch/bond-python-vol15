# ch20_futures_real.py - basis (A34) and correlation (Q05) computed
# from actual settlement prices.
# Data: fi_krx.json (derived from KRX),
#       fi_spread_kr.json (derived from Bank of Korea ECOS)
import os, sys, json
from datetime import date, datetime
from pathlib import Path
from statistics import correlation, mean

if "AIPORT_ROOT" not in os.environ:
    print("Without the site source, read the output files in ch20/out/.")
    sys.exit(2)
def load(n):
    f = Path(os.environ["AIPORT_ROOT"]) / "site/data" / f"fi_{n}.json"
    return json.loads(f.read_text(encoding="utf-8"))["data"]

# data key suffix after the tenor: "-year treasury bond" in Korean
KTB = "\ub144\uad6d\ucc44"
FUT, KTS = load("krx")["fut"], load("krx")["kts"]
cd = load("spread_kr")["series"]["cd"][-1][1] / 100
days = sorted(FUT); d = days[-1]
def fut(y, n):
    v = 1 / (1 + y / 2)
    return sum(2.5 * v**k for k in range(1, 2*n + 1)) + 100 * v**(2*n)

print(f"{d}, CD {cd*100:.2f}%, KRW per contract")
print("Fut  Settle  SpotTh  GrossBas  ScrCarry  YldCarry")
for n in (3, 5, 10):
    ym, px, *_ = FUT[d][f"{n}{KTB}"]
    y, p0 = KTS[d][str(n)] / 100, fut(KTS[d][str(n)] / 100, n)
    end = date(int(ym[:4]), int(ym[4:6]), 18)  # expiry the screen assumes
    t = (end - datetime.strptime(d, "%Y%m%d").date()).days / 365
    v = [(px - p0), (5 - p0 * cd) * t, p0 * (y - cd) * t]
    print(f"{n:>2}y  {px:.2f}  {p0:.2f}"
          + "".join(f"{x*1e6:>+10,.0f}" for x in v))
bs = [FUT[x][f"3{KTB}"][1] - fut(KTS[x]["3"] / 100, 3) for x in days]
print(f"3y gross basis, {len(bs)} trading days:",
      f"{min(bs):+.2f} to {max(bs):+.2f},",
      f"mean {mean(bs):+.2f}")

NM = [f"3{KTB}", f"5{KTB}", f"10{KTB}", f"30{KTB}"]
def rets(k, i):                  # i=1 settlement, 3 underlying spot
    q = [(x, FUT[x][k][0], FUT[x][k][i]) for x in days]
    return {b[0]: b[2] / a[2] - 1
            for a, b in zip(q, q[1:]) if a[1] == b[1]}
for i, tag in ((1, "Futures settlement"), (3, "Underlying spot")):
    R = [rets(k, i) for k in NM]
    com = [x for x in days if all(x in q for q in R)]
    C = [[q[x] for x in com] for q in R]
    print(f"\n{tag}, daily return correlation",
          f"({len(com)} trading days): 3, 5, 10, 30y")
    for a in C:
        print("  " + "".join(f"{correlation(a, b):>6.2f}" for b in C))
print("Days with trades:", ", ".join(
    f"{k.replace(KTB, 'y KTB')} "
    f"{mean(FUT[x][k][2] > 0 for x in days)*100:.0f}%" for k in NM))
