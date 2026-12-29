# Rehace la tabla del informe de desempeño D08 y prueba otra
# regla de anualización.
import sys
from pathlib import Path
from statistics import stdev
HERE = Path(__file__).resolve().parent
sys.path[:0] = [str(HERE), str(HERE.parent / "ch31")]
from ch31_etf_data import load, root
from ch35_fee_synth import cum, net

ES = load(root("ch35/out/ch35_report.txt"), "fi_etf_stats")
def monthly(s):  # precio de fin de mes → rendimiento mensual
    m = {d[:7]: p for d, p in ES[s]}
    k = sorted(m)
    return [m[b] / m[a] - 1 for a, b in zip(k, k[1:])]

def per(r, m, always=False):  # anualiza solo desde 1 año
    t = cum(r[-m:])
    return (1 + t) ** (12 / m) - 1 if always or m >= 12 else t

f, b = monthly("LQD"), monthly("AGG"); N = len(f)
print(f"{N} rendimientos mensuales,"
      f" última fecha de precio {ES['LQD'][-1][0]}")
print("Comisión 0 / 24 / 48.5bp, AGG,"
      " diferencia tras 48.5bp, volatilidad")
for m in (6, 12, 24, N):
    r = [per(net(f, x, 12), m) for x in (0, 24, 48.5)]
    vol = stdev(net(f, 48.5, 12)[-m:]) * 12 ** .5
    print(f"{m:2d} meses", *(f"{x:+.2%}" for x in r), "|",
          f"{per(b, m):+.2%} {r[2] - per(b, m):+.2%} {vol:.2%}")
r = net(f, 48.5, 12)
print(f"Si se anualizan 6 meses: {per(r, 6):+.2%}"
      f" → {per(r, 6, True):+.2%}")
d = [cum(r[i:i + 12]) - cum(b[i:i + 12]) for i in range(N - 11)]
print(f"Ventanas de 12 meses: {len(d)}, supera al índice en"
      f" {sum(x > 0 for x in d)},"
      f" {min(d) * 100:+.2f} ~ {max(d) * 100:+.2f} pp")
