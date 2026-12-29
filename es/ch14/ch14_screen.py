# ch14_screen.py — Ejecuta con node el archivo de pantalla A20 y
# recalcula, fecha por fecha, cómo se movió la participación con las
# tasas reales de los bonos del Tesoro de Corea.
import json, math, re, sys
from pathlib import Path
from statistics import median

HERE = Path(__file__).resolve().parent
sys.path[:0] = [str(HERE), str(HERE.parent / "ch11")]
from ch11_screen import root, screen

ROOT = root("ch14/out/ch14_screen.txt")
from ch14_elb_synth import N, calc

base = screen(ROOT, "A20")
print("[1] Valores iniciales:",
      " / ".join(x for _, x in base["kpis"]))
for name, inp in {"Volatilidad 40%": dict(vol=40),
                  "Tasa 3%": dict(r=3),
                  "Tasa 0%": dict(r=0)}.items():
    print(f"    {name}: participación",
          screen(ROOT, "A20", **inp)["kpis"][2][1])
print("[2] Panel 05: índice al vencimiento / reembolso /"
      " rend. anual ELB / bono del Tesoro")
for row in base["tables"][0]:
    print("   ", " / ".join(row))
load = lambda f: json.loads((ROOT / "site" / "data" / f)
                            .read_text(encoding="utf-8"))["data"]
K = load("fi_krx.json")["kts"]
days = [d for d in sorted(K) if K[d].get("3") is not None]
part = lambda y, v=0.2: calc(math.log(1 + y / 100), v)[3]
hist = [(part(K[d]["3"]), K[d]["3"], d) for d in days]
print(f"[3] Bono del Tesoro a 3 años {days[0]} ~ {days[-1]},"
      f" {len(days)} días hábiles")
for name, h in (("mínima", min(hist)), ("máxima", max(hist)),
                ("final", hist[-1])):
    print(f"    Participación {name} {h[0]:.1%}"
          f" (tasa {h[1]:.3f}%, {h[2]})")
print(f"    Participación mediana {median(h[0] for h in hist):.1%}")
p, y, _ = hist[-1]
kr = (1 + y / 100) ** 3 - 1
be = 100 + 100 * kr / p
d2 = ((math.log(100 / be) + 3 * math.log(1 + y / 100) - 0.06)
      / (0.2 * math.sqrt(3)))   # 0.06 = 0.2² / 2 × 3
print(f"[4] Último día: rendimiento del Tesoro a 3 años {kr:.2%},"
      f" equilibrio {be:.1f}%,\n"
      f"    probabilidad de superarlo {N(d2):.1%}")
print("    Por volatilidad:", "  ".join(
    f"{v}% {part(y, v / 100):.0%}" for v in (15, 20, 25, 30, 40)))
print("[5] Primera frase de la pantalla (plazo de 1 año):")
so = screen(ROOT, "A20", T=1)["so"][0]
# Corta justo después de la fecha entre paréntesis (AAAA-MM-DD)
m = re.match(r".*?\(\d{4}-\d{2}-\d{2}\)", so, re.S)
print("   ", m.group(0) if m else so)
it = load("fi_els.json")["items"][0]
v = {k: int(it[k + "IssuRema"]) for k in ("els", "dls", "elb", "dlb")}
print(f"[6] Saldo en el depositario coreano (KSD): ELB {v['elb']:,},"
      f"\n    {v['elb'] / sum(v.values()):.1%} de los cuatro tipos")
