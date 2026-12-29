# ch17_kr_spread.py - Convierte spreads reales de bonos corporativos
# en tasas de riesgo (A25) y calcula el precio del índice (A27) con el
# motor real. Datos: derivados de ECOS, Banco de Corea
import os, sys, json, subprocess
from pathlib import Path

if "AIPORT_ROOT" not in os.environ:
    print("Si no tienes el código fuente del sitio, consulta los",
          "archivos de salida en ch17/out/.")
    sys.exit(2)
ROOT = Path(os.environ["AIPORT_ROOT"]).resolve()
f = ROOT / "site/data/fi_spread_kr.json"
J = json.loads(f.read_text(encoding="utf-8")); D = J["data"]
last = {k: v[-1][1] for k, v in D["series"].items()}
sp = [(last[k] - last["ktb3"]) / 100 for k in ("aa", "bbb")]
JS = """
const FI = require(process.argv[1]), S = JSON.parse(process.argv[2]);
const inv = (s, r, T, f) =>
  FI.brentq(l => FI.cdsS(l, .4, r, T, f) - s, 1e-7, 2);
const px = d => { const x = .00345 + d / 1e4;
  const L = FI.cdsLegs(inv(x, .04, 5, 4), .4, .04, 5, 4);
  return [d, L.pay + L.acc, 100 - 100 * (L.pay + L.acc) * (x - .00406)]; };
console.log(JSON.stringify({ lam: S.map(s => inv(s, .05, 3, 1)),
  idx: inv(.00345, .04, 5, 4), px: [0, -25, 100, 200].map(px) }));
"""
eng = (ROOT / "site/assets/fi-engine.js").as_posix()
p = subprocess.run(
    [os.environ.get("NODE", "node"), "-e", JS, eng, json.dumps(sp)],
    capture_output=True, encoding="utf-8", check=True)
o = json.loads(p.stdout)
print(J["data_as_of"], "Nota  Spread   Motor   s/(1-R)")
for g, s, l in zip(("AA-", "BBB-"), sp, o["lam"]):
    print(f"{g:>14} {s*1e4:>6.0f}bp   {l*100:>6.2f}%  {s/0.6*100:>6.2f}%")

K = {d[:7]: x for d, x in D["long"]["ktb3"]}
v = [(round((x - K[d[:7]]) * 100, 6), d[:7])
     for d, x in D["long"]["aa"] if d[:7] in K]
cur = round(sp[0] * 1e4, 6)
print(f"AA- fin de mes, {len(v)} meses {v[0][1]}~{v[-1][1]}:",
      f"{min(v)[0]:.0f}~{max(v)[0]:.0f}bp (máximo {max(v)[1]}),",
      "percentil actual",
      f"{sum(x <= cur for x, _ in v)/len(v)*100:.0f}%")

print(f"\nÍndice: tasa de riesgo implícita {o['idx']*100:.4f}%")
_, D0, p0 = o["px"][0]
print("Cambio   Precio  Var. precio  Pantalla (-D x cambio)")
for d, _, x in o["px"]:
    print(f"{d:>+4}bp {x:>8.3f}  {x-p0:>+7.3f}  {0-D0*d/100:>+7.3f}")
