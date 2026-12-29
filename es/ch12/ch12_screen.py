# ch12_screen.py — Ejecuta con node el archivo de pantalla A17, lo
# compara con la fórmula en Python y recalcula los diferenciales reales
# que usa la frase «Qué mostró el pasado» de la pantalla.
import json, sys
from pathlib import Path
from statistics import median

HERE = Path(__file__).resolve().parent
sys.path[:0] = [str(HERE), str(HERE.parent / "ch11")]
from ch11_screen import root, screen

ROOT = root("ch12/out/ch12_screen.txt")
load = lambda f: json.loads((ROOT / "site" / "data" / f)
                            .read_text(encoding="utf-8"))["data"]
base = screen(ROOT, "A17")
print("[1] Panel 04: ratio de colateral / recuperación"
      " / diferencial\n    / precio / pérdida")
for row in base["tables"][0]:
    print("   ", " / ".join(row))
print("[2] Cambio de entradas: recuperación / diferencial"
      "\n    / sin garantía / precio")
for name, inp in {
        "Colateral 80%": dict(oc=80),
        "Colateral 50%, recup. del emisor 20%": dict(oc=50, ri=20),
        "Colateral 80%, tasa de riesgo 8%": dict(oc=80, lam=8),
        "Colateral 80%, plazo 10 años": dict(oc=80, T=10)}.items():
    k = [x for _, x in screen(ROOT, "A17", **inp)["kpis"]]
    print(f"    {name}: " + " / ".join(k))
s = {k: {r[0]: r[1] for r in v} for k, v
     in load("fi_spread_kr.json")["series"].items()}
days = sorted(set(s["aa"]) & set(s["bbb"]) & set(s["ktb3"]))
print(f"[3] Diferencial a 3 años (pb) {days[0]} ~ {days[-1]},"
      f" {len(days)} días hábiles\n"
      "    mínimo / mediana / máximo / último")
for name, a, b in (("AA- − Tesoro", "aa", "ktb3"),
                   ("BBB- − Tesoro", "bbb", "ktb3"),
                   ("BBB- − AA-", "bbb", "aa")):
    g = [(s[a][d] - s[b][d]) * 100 for d in days]
    print(f"    {name}: {min(g):.1f} / {median(g):.1f}"
          f" / {max(g):.1f} / {g[-1]:.1f}")
M = load("fi_market_map.json")
C = M["products"]["covered"]
cp = sorted(r["cpn"] for r in C["rows"])
yr = sorted(r["yrs"] for r in C["rows"])
bal = sum(r["bal"] for r in C["rows"]) / 1e12
print(f"[4] Mapa de productos ({M['asof']}): {C['n']} bonos cubiertos,"
      f"\n    saldo {bal:.2f} billones de KRW"
      f"\n    cupón {cp[0]:.2f}~{cp[-1]:.2f}%,"
      f" plazo restante {yr[0]:.1f}~{yr[-1]:.1f} años")
