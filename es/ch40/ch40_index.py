"""Capítulo 40: ejecuta las 84 pantallas con sus valores iniciales y
crea la tabla del índice. Los nombres de pantalla vienen del menú del
sitio; los números de capítulo, de la tabla del libro original."""
import json, os, re, subprocess, sys
from pathlib import Path
R = os.environ.get("AIPORT_ROOT")
if not R:
    print("Falta AIPORT_ROOT. Consulte ch40/out/.")
    sys.exit(2)
CH = """B01 Q13|B02 B04 A01 Q04 R03|A01 A02 A03 Q10 Q11|A33
B05 A04 A36 Q06 Q08|B07 A05|A06 A07|A08 A09 A15 A16|B06 A10
A11 A12|A13|A17|B06 A18|A20|A22 A23 Q07|A24|A25 A27
A21 A26 A28 A32|A29 A30 A31 A37|A34 A35 Q05|C01|C12|C02
C03 Q12|C04 C05|C06 C07 C08|C09 C10|C11|D01 D02 R01
P01 P02 P06|P03 P04 Q09|Q01 Q02 Q03|D03|D04 D05|D08 P05
D06|D07|E01 E02|A01"""           # del capítulo 1 al 39, en orden
where = {}
for c, row in enumerate(re.split(r"[|\n]", CH), 1):
    for i in row.split(): where.setdefault(i, []).append(c)
JS = r"""
const fs = require("fs"), S = process.argv[1] + "/site/";
const rd = p => fs.readFileSync(S + p, "utf8");
const G = globalThis, out = [];
G.window = G; G.location = { search: "" };
G.document = { getElementById: () => null };
G.FI = require(S + "assets/fi-engine.js");
G.FIC = require(S + "assets/fi-core.js");
new Function(rd("assets/fi-ui.js"))();
const U = G.FIUI;
const J = n => JSON.parse(rd(`data/${n}.json`));
const cnt = (h, t) => h.split("<" + t).length - 1;
async function one(f) {
  let D; U.mount = d => { D = d; };
  new Function(rd("assets/screens/" + f))();
  let tx = D.t.es;
  if (Array.isArray(D.t.lead)) tx = Object.fromEntries(
    Object.entries(D.t).map(([k, a]) => [k, a[2]]));
  const v = {}, ctx = { ...U, tx, M: Math,
    t: (k, v) => U.tpl(tx[k], v), LANG: "es", $: () => null, ds: {},
    data: async n => J(n) };
  for (const n of D.data || []) ctx.ds[n] = J(n);
  for (const d of D.inputs || []) v[d.id] =
    d.type === "select" && !d.str && !isNaN(+d.value)
      ? +d.value : d.value;
  if (D.init) await D.init(ctx, () => {});
  const r = D.calc ? D.calc(v, ctx) : D.render(v, ctx);
  const P = r.panels.filter(p => !(p.keep && !p.html));
  const h = P.map(p => p.html || "").join("");
  out.push([D.id, U.NAME[D.id][2],
    Object.keys(v).length, r.kpis.length, P.length,
    cnt(h, "svg"), cnt(h, "table")]);
}
(async () => {
  const L = fs.readdirSync(S + "assets/screens").sort();
  for (const f of L) await one(f);
  fs.writeSync(1, JSON.stringify(out)); process.exit(0);
})();
"""
NODE = os.environ.get("NODE", "node")
p = subprocess.run([NODE, "-e", JS, R], text=True,
                   capture_output=True, encoding="utf-8")
if p.returncode: sys.exit(p.stderr[-600:])
X = json.loads(p.stdout)
print("Id   Cap.   Entr Cifr Pan. Gráf Tabl  Nombre")
for i, name, *n in X:
    ch = ",".join(map(str, where[i]))
    print(f"{i}  {ch:<6}", *(f"{k:>4}" for k in n), "",
          name)
print("Pantallas", len(X),
      "| Total entradas, cifras, paneles, gráficos, tablas",
      *(sum(x[k] for x in X) for k in range(2, 7)))
