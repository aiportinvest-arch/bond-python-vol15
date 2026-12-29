# Recalcula C05 con datos reales de tipo de cambio y tasas, y verifica
# el supuesto de C04 de una "variación diaria de 5 bp"
import json, math, sys
from pathlib import Path
from statistics import stdev
HERE = Path(__file__).resolve().parent
sys.path[:0] = [str(HERE), str(HERE.parent / "ch21")]
from ch21_screen_host import root, screen

ROOT = root("ch25_fx_hedge")

def load(name):
    f = ROOT / "site" / "data" / f"{name}.json"
    return json.loads(f.read_text(encoding="utf-8"))["data"]

PX, SP = load("fi_etf_stats"), load("fi_spread_kr")["series"]
# volatilidad del bono, correlación bono-tipo de cambio
B, C, USD = 0.06, -0.20, dict(PX["KRW=X"])
RATE = {"dólar": list(USD.values()),
        "euro": [x * USD[d] for d, x in PX["EURUSD=X"] if d in USD],
        "yen": [USD[d] / x for d, x in PX["JPY=X"] if d in USD]}

def total_vol(h, fx):
    u = (1 - h) * fx
    return math.sqrt(B * B + u * u + 2 * C * B * u)

def fx_vol(p):
    return stdev(b / a - 1 for a, b in zip(p, p[1:])) * math.sqrt(252)

p = RATE["dólar"][-501:]
fx, m1 = fx_vol(p), [b / a - 1 for a, b in zip(p, p[21:])]
mv = min(1, max(0, 1 + C * B / fx))
cd, sofr = SP["cd"][-1][1], load("fi_sofr")["rows"][-1][1]
cost = round((cd - sofr) / 0.05) * 0.05 / 100
print(f"[1] CD {cd:.2f}% - SOFR {sofr:.2f}%"
      f" → resultado anual de la cobertura {cost:.2%}")
print("[2] Cobertura / peor mes / 5% inferior / mejor mes / vol. total")
for h in (0, 0.5, mv, 1):
    a = sorted((1 - h) * x + cost * h / 12 for x in m1)
    print(f"  {h:4.0%} {a[0]:+.2%} {a[int(0.05 * len(a))]:+.2%}"
          f" {a[-1]:+.2%} {total_vol(h, fx):.2%}")
k = screen(ROOT, "C05")["kpis"]
mine = (fx, total_vol(0.5, fx), mv, cost / 2)
print("Pantalla:", ", ".join(f"{x:.2%}" for x in k),
      "| diferencia máxima"
      f" {max(abs(a - b) for a, b in zip(mine, k)):.0e}")
print("[3] Volatilidad cambiaria:", ", ".join(
    f"{n} {fx_vol(q[-501:]):.2%}" for n, q in RATE.items()))
print("    Cobertura de mínima volatilidad por correlación:", ", ".join(
    f"{c:+.0%} → {min(1, 1 + c * B / fx):.0%}"
    for c in (-.6, -.4, -.2, 0, .2)))
print("[4] Desviación estándar de la variación diaria de las tasas,"
      " últimos 250 días")
for n, y in (("Bono del Tesoro de Corea a 3 años",
              [x for _, x in SP["ktb3"]]),
             ("Bono del Tesoro de EE. UU. a 5 años",
              [r[7] for r in load("fi_curves")["rows"]])):
    y = y[-251:]
    s = stdev(b - a for a, b in zip(y, y[1:])) * 100
    print(f"  {n:<35} {s:.1f}bp")
