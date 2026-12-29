# ch20_futures_real.py - Base (A34) y correlación (Q05) con precios
# de liquidación reales.
# Datos: fi_krx.json (derivado de KRX),
#        fi_spread_kr.json (derivado de ECOS, Banco de Corea)
import os, sys, json
from datetime import date, datetime
from pathlib import Path
from statistics import correlation, mean

if "AIPORT_ROOT" not in os.environ:
    print("Si no tienes el código del sitio, lee los archivos de"
          " salida en ch20/out/.")
    sys.exit(2)
def load(n):
    f = Path(os.environ["AIPORT_ROOT"]) / "site/data" / f"fi_{n}.json"
    return json.loads(f.read_text(encoding="utf-8"))["data"]

# Sufijo de las claves del JSON: "años, bono del Tesoro" en coreano
GB = "\ub144\uad6d\ucc44"
FUT, KTS = load("krx")["fut"], load("krx")["kts"]
cd = load("spread_kr")["series"]["cd"][-1][1] / 100
days = sorted(FUT); d = days[-1]
def fut(y, n):
    v = 1 / (1 + y / 2)
    return sum(2.5 * v**k for k in range(1, 2*n + 1)) + 100 * v**(2*n)

print(f"{d}, CD {cd*100:.2f}%, KRW por contrato")
print(f"{'Futuro':<7}{'Liq.':>8}{'Teór.':>8}{'Base tot.':>10}"
      f"{'C.pant.':>10}{'C.rend.':>10}")
print("(Liq.: liquidación; Teór.: contado teórico;"
      " C.: carry de pantalla/rendimiento)")
for n in (3, 5, 10):
    ym, px, *_ = FUT[d][f"{n}{GB}"]
    y, p0 = KTS[d][str(n)] / 100, fut(KTS[d][str(n)] / 100, n)
    # vencimiento que supone la pantalla
    end = date(int(ym[:4]), int(ym[4:6]), 18)
    t = (end - datetime.strptime(d, "%Y%m%d").date()).days / 365
    v = [(px - p0), (5 - p0 * cd) * t, p0 * (y - cd) * t]
    print(f"{n:>2} años  {px:.2f}  {p0:.2f}"
          + "".join(f"{x*1e6:>+10,.0f}" for x in v))
bs = [FUT[x][f"3{GB}"][1] - fut(KTS[x]["3"] / 100, 3) for x in days]
print(f"Base total a 3 años, {len(bs)} días hábiles:",
      f"{min(bs):+.2f} a {max(bs):+.2f}, media {mean(bs):+.2f}")

NM = [f"{n}{GB}" for n in (3, 5, 10, 30)]
def rets(k, i):              # i=1 liquidación, 3 contado subyacente
    q = [(x, FUT[x][k][0], FUT[x][k][i]) for x in days]
    return {b[0]: b[2] / a[2] - 1
            for a, b in zip(q, q[1:]) if a[1] == b[1]}
for i, tag in ((1, "liquidación del futuro"),
               (3, "contado subyacente")):
    R = [rets(k, i) for k in NM]
    com = [x for x in days if all(x in q for q in R)]
    C = [[q[x] for x in com] for q in R]
    print(f"\nCorrelación de rendimientos diarios, {tag}")
    print(f"({len(com)} días hábiles): 3, 5, 10 y 30 años")
    for a in C:
        print("  " + "".join(f"{correlation(a, b):>6.2f}" for b in C))
print("Días con operaciones:", ", ".join(
    f"{k.replace(GB, ' años')} "
    f"{mean(FUT[x][k][2] > 0 for x in days)*100:.0f}%" for k in NM))
