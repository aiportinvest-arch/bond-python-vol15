"""Capítulo 30: ejecuta con node las pantallas P01 y P02 y extrae la
conclusión y la tabla de restricciones al cambiar tipo y régimen."""
import json, os, subprocess, sys

if not os.environ.get("AIPORT_ROOT"):
    print("Si no tiene el código fuente del sitio, "
          "lea los archivos de salida en ch30/out/.")
    sys.exit(2)
NODE = os.environ.get("NODE", "node")
JS = r"""
const fs = require("fs"), R = process.env.AIPORT_ROOT + "/site/", [id, ...sets] = process.argv.slice(1);
global.FI = require(R + "assets/fi-engine.js"); global.FIC = require(R + "assets/fi-core.js");
let S; const n = (x, d = 2) => Number(x).toFixed(d), g = x => x > 0 ? "+" : "", no = () => "";
const F = { n, pct: (x, d = 2) => n(x * 100, d) + "%", spct: (x, d = 2) => g(x) + n(x * 100, d) + "%", sn: (x, d = 2) => g(x) + n(x, d) };
const row = x => x.map(c => c && c.v !== undefined ? c.v : c).join(" | ");
const heat = (r, c, f, o) => [["", ...c], ...r.map((x, i) => [x, ...c.map((_, j) => o.fmt(f(i, j)))])].map(row).join("\n") + "\n";
const charts = { line: no, cols: no, bars: no, heat, table: (h, r) => [h, ...r].map(row).join("\n") + "\n" };
const I = (id, value) => ({ id, value });
global.FIUI = { R: (i, l, a, b, s, v) => I(i, v), Sel: (i, l, o, v) => I(i, v), Chk: (i, l, v) => I(i, v), mount: d => S = d,
  replayInit: no, replayPanel: (c, k) => { c.state.i = k - 1; return { title: "", html: "" }; } };
(0, eval)("(()=>{" + fs.readFileSync(R + "assets/screens/" + id + ".js", "utf8") + "\n})()");
const ds = {}; (S.data || []).forEach(k => ds[k] = JSON.parse(fs.readFileSync(R + "data/" + k + ".json", "utf8")));
const tx = Array.isArray(S.t.lead) ? Object.fromEntries(Object.entries(S.t).map(([k, a]) => [k, a[2]])) : S.t.es;
const v = {}; S.inputs.forEach(i => v[i.id] = i.value);
sets.forEach(s => { const [k, x] = s.split("="); v[k] = typeof v[k] === "string" ? x : +x; });
const t = (k, o) => (tx[k] ?? k).replace(/\{(\w+)\}/g, (m, q) => o && o[q] !== undefined ? o[q] : m);
const o = (S.calc || S.render).call(S, v, { t, tx, F, charts, ds, LANG: "es", state: {} }), st = x => String(x).replace(/<[^>]+>/g, "");
console.log(JSON.stringify({ concl: st(o.concl), panels: o.panels.map(p => [st(p.title), st(p.html)]) }));
"""
# Títulos de los paneles de P02 en español
CHK = "Semáforo de restricciones"
CMP = "Mínima varianza frente"
WGT = "Resultado — pesos"


def screen(name, *sets):
    p = subprocess.run([NODE, "-e", JS, name, *sets],
                       capture_output=True, text=True,
                       encoding="utf-8", check=True)
    return json.loads(p.stdout)


def table(r, key):
    return [x.split(" | ") for t, h in r["panels"] if key in t
            for x in h.split("\n") if " | " in x]


for sets in (["rg=US"], ["fl=20"], ["rg=KR"]):
    print("P01", *sets, "|",
          screen("P01", *sets)["concl"].split(". ")[0])

print("\nP02 tipo             Obj.  Cart.   Vol.    "
      "Créd./tope    Mayor peso")
for ty, name in (("ins", "Aseguradora"), ("brk", "Casa de valores"),
                 ("am", "Gestora"), ("pen", "Fondo de pensiones"),
                 ("ind", "Individuo")):
    r = screen("P02", "ty=" + ty)
    c = [x[1] for x in table(r, CHK)[1:]]
    port, goal = c[0].replace(" a", "").split(" / ")
    print(f"{name:<18}  {goal:>5}  {port:>5}   "
          f"{table(r, CMP)[1][1]}   {c[1]:<13} "
          f"{c[2].split(' — ')[0]}")

print("\nP02 aseguradora, con el régimen elegido a mano")
for g, name in ((0, "① Alza de tasas"), (1, "② Baja de tasas"),
                (4, "⑤ Ampl. diferenc.")):
    r = screen("P02", "ty=ins", f"rg={g}")
    c = [x[1] for x in table(r, CHK)[1:]]
    goal = c[0].split(" / ")[1].replace(" a", " años")
    print(f"{name:<17} obj. {goal}  vol. {table(r, CMP)[1][1]}"
          f"  créd./tope {c[1]}")

# Clase de cada uno de los 8 candidatos (KR = ETF coreano;
# "Estab. mon." = bonos de estabilización monetaria a corto plazo)
KIND = ["Agregado KR 1", "Agregado KR 2", "Estab. mon. KR",
        "Tasa CD KR", "SHY", "IEF", "AGG", "LQD(crédito)"]
print("\nP02 pesos de la aseguradora (mínima varianza)")
for k, x in zip(KIND, table(screen("P02", "ty=ins"), WGT)[1:]):
    print(f"  {k:<14} duración {x[1]:<12} vol. {x[2]:>5}"
          f"  peso {x[4]:>6}")
