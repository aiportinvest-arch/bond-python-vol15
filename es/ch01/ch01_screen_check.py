# Cap. 1: coteja con la pantalla (B01.js) y lee el tamaño del mercado.
import json, os, subprocess, sys
from pathlib import Path
from ch01_product_map import prices, NAME
if "AIPORT_ROOT" not in os.environ:
    print("Falta AIPORT_ROOT. Lea la salida guardada en out/.")
    sys.exit(2)
ROOT = Path(os.environ["AIPORT_ROOT"])
JS = r"""
const fs = require("fs"), R = process.argv[1]; let S;
const rd = f => fs.readFileSync(R + "/site/" + f, "utf8");
global.FI = require(R + "/site/assets/fi-engine.js");
global.FIUI = { mount: s => { S = s; } }; 
new Function(rd("assets/screens/B01.js"))();
const ds = {};
for (const k of S.data)
  ds[k] = JSON.parse(rd(`data/${k}.json`));
const n = (x, d = 2) => x.toFixed(d);
const p = (x, d) => n(x * 100, d) + "%";
const F = { n, pct: p, spct: p, bp: x => n(x * 1e4, 0) + " bp" };
const t = (k, o = {}) => String(S.t.es[k] ?? k)
  .replace(/\{(\w+)\}/g, (_, a) => o[a] ?? "");
const charts = new Proxy({}, { get: () => () => "" });
const ctx = { F, ds, t, T: x => x ? x.es : "", LANG: "es",
  NAME: {}, href: () => "", charts };
const v = {}, out = {};
for (const i of S.inputs) v[i.id] = i.value;
for (const [prod] of S.inputs[0].opts) {
  const r = S.render({ ...v, prod }, ctx);
  const re = /sensibilidad cerca de ([\d.]+) años/;
  const du = r.so.join(" ").match(re)[1];
  out[prod] = [r.kpis[0][1], du];
}
console.log(JSON.stringify(out));
"""
def load(f): return json.loads((ROOT / f).read_bytes())
r = subprocess.run(
    [os.environ.get("NODE", "node"), "-e", JS, str(ROOT)],
    stdout=subprocess.PIPE, encoding="utf-8", check=True)
scr = json.loads(r.stdout)
p, up, dn = prices(), prices(y=.0401), prices(y=.0399)
# Sens.pant = sensibilidad que muestra la pantalla
print("Pantalla    Python Sens.pant   Recálculo")
for k in p:
    base = 100 if k == "irs" else p[k]
    d = (dn[k] - up[k]) / base / 2e-4
    a, b = scr[k]; d = round(d, 2) + 0.0
    print(f"{a:>8}{p[k]:>10.3f}{b:>10}{d:>12.2f}  {NAME[k]}")

m = load("site/data/fi_market_map.json")
d, kd = m["data"], m["data"]["kinds"]
tot = sum(a["bal"] for a in kd.values())
print(f"\n{m['data_as_of']} {d['total']:,} emisiones, "
      f"{tot / 1e12:,.1f} billones de KRW")
print("   Peso    Emis. /emisión  (cientos de millones de KRW)")
# Claves coreanas de "kinds" en los datos: tipo de bono
KIND = {
    "\uad6d\ucc44": "Tesoro",  # bonos del Tesoro
    "\uae08\uc735\ucc44": "Financieros",  # bonos financieros
    # bonos corporativos generales
    "\uc77c\ubc18\ud68c\uc0ac\ucc44": "Corporativos",
}
for k, name in KIND.items():
    b, n = kd[k]["bal"], kd[k]["n"]
    print(f"{b / tot:>7.1%}{n:>9,}{b / n / 1e8:>9,.0f}  {name}")
print(f"Con call: {d['call']:,} emisiones; "
      f"con put: {d['put']:,} emisiones")
