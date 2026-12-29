# ch15_abs_screen.py — Ejecuta con node las pantallas A22 y A23,
# reescribe la cascada de pérdidas y mide la oscilación de cada
# tramo con precios reales de ETF.
import json, sys
from pathlib import Path

HERE = Path(__file__).resolve().parent
sys.path[:0] = [str(HERE), str(HERE.parent / "ch11")]
from ch11_screen import root, screen

ROOT = root("ch15/out/ch15_abs_screen.txt")
load = lambda f: json.loads((ROOT / "site" / "data" / f)
                            .read_text(encoding="utf-8"))["data"]
kpi = lambda sid, **o: " / ".join(
    x for _, x in screen(ROOT, sid, **o)["kpis"])
print("[1] A22, valores iniciales:", kpi("A22"))

def waterfall(loss, tr):             # fi-engine.js:368
    out, rem = [], loss
    for w in reversed(tr):           # llena desde el final (equity)
        out.append(min(rem, w))
        rem -= out[-1]
    return out[::-1]

print("[2] Pérdida del pool: equity / mezzanine / sénior"
      " (pérdida en pp, tasa de pérdida)")
W = [0.80, 0.15, 0.05]
for loss in (0.03, 0.12, 0.17, 0.30):
    a = waterfall(loss, W)
    print(f"    {loss:4.0%}: " + " / ".join(
        f"{x * 100:.1f}({x / w:.1%})"
        for x, w in zip(a[::-1], W[::-1])))
print("[3] A23: equity / mezzanine / sénior / pérdida esperada PF")
for name, inp in {
        "Valores iniciales": {}, "Exceso de spread 5%": dict(xs=5),
        "Mezzanine 5%": dict(mz=5), "PF activado": dict(pf=True),
        "Sénior 90%, mezzanine 30%": dict(sr=90, mz=30)}.items():
    print(f"    {name}: " + kpi("A23", **inp))
E = load("fi_etf_stats.json")
print("[4] ETF con datos públicos de precios:"
      " rendimiento / caída máxima / fecha del mínimo")
for k in ("JAAA", "CLOZ", "MBB", "AGG"):
    pk, low = 0.0, (0.0, "")
    for r in E[k]:
        pk = max(pk, r[1])
        low = min(low, (r[1] / pk - 1, r[0]))
    print(f"    {k}: {E[k][-1][1] / E[k][0][1] - 1:+.1%}"
          f" / {low[0]:.2%} / {low[1]}")
print(f"    Muestra: {E['JAAA'][0][0]} a {E['JAAA'][-1][0]},"
      f" {len(E['JAAA'])} días hábiles")
q = [a[1] / b[1] for a, b in zip(E["MBB"], E["AGG"])]
rel = [y / x - 1 for x, y in zip(q, q[60:])]
print(f"    MBB/AGG, rendimiento relativo a 60 días hábiles:"
      f" {min(rel):+.2%} a {max(rel):+.2%}")
