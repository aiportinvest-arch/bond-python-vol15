# ch13_screen.py — Ejecuta con node el archivo de pantalla A18, lo
# compara con el resultado de Python y vuelve a sumar los saldos del
# depositario central de valores de Corea (KSD).
import json, sys
from pathlib import Path

HERE = Path(__file__).resolve().parent
sys.path[:0] = [str(HERE), str(HERE.parent / "ch11")]
from ch11_screen import root, screen

ROOT = root("ch13/out/ch13_screen.txt")
print("[1] Entrada: pago anticipado / toque / pérdida /"
      " vida (años) / rendimiento esperado")
for name, inp in {
        "Valores iniciales": {}, "Volatilidad 40%": dict(vol=40),
        "Cupón 15%": dict(cpn=15),
        "Step-down 0": dict(sd=0), "Knock-in 70%": dict(ki=70),
        "DLS": dict(kind="dls"),
        "Trayectorias 30,000": dict(np=30000)}.items():
    k = [x for _, x in screen(ROOT, "A18", **inp)["kpis"]]
    print(f"    {name}: " + " / ".join(k))
D = json.loads((ROOT / "site" / "data" / "fi_els.json")
               .read_text(encoding="utf-8"))
it = D["data"]["items"][0]
iss = D["data"]["issuers"]
print(f"[2] Saldos del KSD ({D['data_as_of']}),"
      f" {len(iss)} casas de bolsa")
print("    Fila total / suma de casas de bolsa /"
      " cuota de las 5 mayores / n.º de emisiones")
for k in ("els", "dls", "elb", "dlb"):
    v = sorted((i[k] for i in iss), reverse=True)
    print(f"    {k.upper()} {int(it[k + 'IssuRema']):,} /"
          f" {sum(v):,.0f} / {sum(v[:5]) / sum(v):.1%} /"
          f" {int(it[k + 'UnredSecncnt']):,}")
