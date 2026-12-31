# Capítulo 3: coteja la tabla de tenencia a 1 año de A02
# y la distribución de la negociación de Q10.
import json, math, os, subprocess, sys
from pathlib import Path
from statistics import median
from ch03_amort_strips import price
if "AIPORT_ROOT" not in os.environ:
    print("Falta AIPORT_ROOT. Consulte las salidas en out/.")
    sys.exit(2)
ROOT = Path(os.environ["AIPORT_ROOT"])
JS = r"""
const fs = require("fs"), R = process.argv[1]; let S, rows;
const rd = f => fs.readFileSync(R + "/site/" + f, "utf8");
const inp = (id, ...a) => ({ id, value: a.at(-1) });
global.FI = require(R + "/site/assets/fi-engine.js");
global.FIUI = { mount: s => { S = s; }, Sel: inp, Chk: inp,
  R: (id, l, a, b, st, value) => ({ id, value }) };
new Function(rd("assets/screens/A02.js"))();
const ds = {};
for (const k of S.data)
  ds[k] = JSON.parse(rd(`data/${k}.json`));
const n = (x, d = 2) => x.toFixed(d);
const pct = (x, d) => n(x * 100, d) + "%";
const e = () => "", table = (h, r) => (rows = r, "");
const F = { n, pct, spct: pct, bp: x => n(x * 1e4, 0) };
const ctx = { F, ds, t: k => k, LANG: "es",
  charts: { line: e, bars: e, cols: e, table } };
const v = {}; for (const i of S.inputs) v[i.id] = i.value;
const f = am => { const r = S.render({ ...v, am }, ctx);
  return { wal: r.kpis[1][1], rows }; };
console.log(JSON.stringify([f(v.am), f("equal")]));
"""
def load(f): return json.loads((ROOT / f).read_bytes())
r = subprocess.run(
    [os.environ.get("NODE", "node"), "-e", JS, str(ROOT)],
    stdout=subprocess.PIPE, encoding="utf-8", check=True)
a, b = json.loads(r.stdout)

def p4(y):
    return sum((1 + 100 * (k == 16)) / (1 + y / 4) ** k
               for k in range(1, 17))
def hold(y0, y1):  # cupón 4%, trimestral, 5 años → 4 años
    p = price(False, y0); return (p4(y1) + 4 - p) / p
g = hold(.037, .037); lo, hi = 0.0, .1
for _ in range(60):  # ampliación que empata con el Tesoro
    m = (lo + hi) / 2
    lo, hi = (m, hi) if hold(.04, .04 + m) > g else (lo, m)
print(f"Tesoro a 1 año {g:.2%},",
      f"ampliación de equilibrio {lo * 1e4:.1f}pb")
for d, row in zip((0, 10, 25, 50, 100, 200), a["rows"]):
    r = hold(.04, .04 + d / 1e4)
    print(f"+{d:>3}pb {r:>7.2%}  pantalla {row[1]}")
same = "no cambia" if a["rows"] == b["rows"] else "cambia"
print(f"Cuotas iguales: plazo medio {a['wal']} → {b['wal']},",
      f"esta tabla {same}")

mm = load("site/data/fi_market_map.json")["data"]["products"]
trd = load("site/data/fi_krx.json")["data"]["trd"]["isin"]
KD = dict(gov="Tesoro", muni="Municipal", agency="Agencias",
          fin="Financiero", corp="Corporativo",
          sub="Subordinado", perp="Híbrido perpetuo",
          cb="Convertible", mbs="MBS", abs="ABS")
seen, vol = set(), {}
for k in KD:  # cada bono cuenta solo en su primera categoría
    ids = dict.fromkeys(x["isin"] for x in mm[k]["rows"])
    ids = [i for i in ids if i not in seen]; seen.update(ids)
    vol[k] = [(trd.get(i) or [0, 0])[1] or 0 for i in ids]
def conc(v):  # cuota del 10% de bonos con mayor volumen
    v = sorted((x for x in v if x > 0), reverse=True)
    c = sum(v[:math.ceil(len(v) * .1)]) / sum(v)
    return f"{c:.0%}" if len(v) > 4 else "—"
al = [x for v in vol.values() for x in v]
t = [x for x in al if x > 0]
# N.º: bonos; Oper.: bonos con operaciones
print("\nN.º Oper.  % volumen Top 10% Tipo")
for k, v in vol.items():
    n, w = sum(x > 0 for x in v), sum(v) / sum(t)
    print(f"{len(v):>3}{n:>6}{w:>11.3%}{conc(v):>8}", KD[k])
print(f"De {len(al)} bonos, {len(t)} con operaciones;",
      f"máximo/mediana {max(t) / median(t):,.0f} veces")
