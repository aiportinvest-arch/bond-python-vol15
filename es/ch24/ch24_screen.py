# Ejecuta por calificación los archivos de pantalla C03 (migración de
# calificaciones) y Q12 (probabilidad de default a varios años)
import json, sys
from pathlib import Path
HERE = Path(__file__).resolve().parent
sys.path[:0] = [str(HERE), str(HERE.parent / "ch21")]
from ch21_screen_host import root, screen

ROOT = root("ch24_screen")
num = lambda s: float(str(s).replace("<b>", "").replace("</b>", "").strip(" %"))

def row(label, **over):
    r = screen(ROOT, "C03", **over)
    n = r["note"].get("so1") or r["note"]["so1n"]
    k = r["kpis"]
    print(f"  {label:8} {num(n['m']):7.2%} {num(n['mig']):7.2%} "
          f"{num(n['q99']):7.2%} | {k[0]:6.2%} {k[1]:7.2%} {k[4]:5.2f}")

print("[1] Monte Carlo: media, migración, peor 1%"
      " | PD matriz, peor tasa de default, VaR")
for g in ("AAA", "A", "BBB", "BB", "B", "CCC"):
    row(g, g=g)
row("Corr 1%", rho=1)
row("Corr 30%", rho=30)
row("PD 0.17%", pd=0.17)
print("[2] Tabla de umbrales y pruebas T43 a T46")
f = ROOT / "site" / "data" / "fi_tests.json"
T = {t["id"]: t["got"]
     for t in json.loads(f.read_text(encoding="utf-8"))["results"]}
for g, j, t in (("AAA", 1, "T43"), ("AAA", 2, "T44"),
                ("BBB", 1, "T45"), ("BBB", 7, "T46")):
    s = screen(ROOT, "C03", g=g)["table"][0][j]
    print(f"  {g} | {s[0]:3} pantalla {s[2]:+.4f}  {t} {T[t]:+.4f}")
print("[3] Q12, 5 años: default acum. / se mantiene / sube / baja (%)")
for g in ("A", "BBB", "BB", "B"):
    k = screen(ROOT, "Q12", g=g)["kpis"]
    print(f"  {g:3}", *(f"{num(x):6.2f}" for x in [k[0], k[2], *k[3].split("/")]))
