"""Chapter 30: run the screen code (P01, P02) in node and print the conclusions and constraint tables by type and regime."""
import json, os, subprocess, sys

if not os.environ.get("AIPORT_ROOT"):
    print("Without the site source, read the output files in ch30/out/.")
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
const tx = Array.isArray(S.t.lead) ? Object.fromEntries(Object.entries(S.t).map(([k, a]) => [k, a[1]])) : S.t.en;
const v = {}; S.inputs.forEach(i => v[i.id] = i.value);
sets.forEach(s => { const [k, x] = s.split("="); v[k] = typeof v[k] === "string" ? x : +x; });
const t = (k, o) => (tx[k] ?? k).replace(/\{(\w+)\}/g, (m, q) => o && o[q] !== undefined ? o[q] : m);
const o = (S.calc || S.render).call(S, v, { t, tx, F, charts, ds, LANG: "en", state: {} }), st = x => String(x).replace(/<[^>]+>/g, "");
console.log(JSON.stringify({ concl: st(o.concl), panels: o.panels.map(p => [st(p.title), st(p.html)]) }));
"""


def screen(name, *sets):
    p = subprocess.run([NODE, "-e", JS, name, *sets], capture_output=True, text=True, encoding="utf-8", check=True)
    return json.loads(p.stdout)


def table(r, key):
    return [x.split(" | ") for t, h in r["panels"] if key in t for x in h.split("\n") if " | " in x]


for sets in (["rg=US"], ["fl=20"], ["rg=KR"]):
    print("P01", *sets, "|", screen("P01", *sets)["concl"].split(". ")[0])

print("\nP02 type        target   port   vol     credit/cap    largest weight")
for ty, name in (("ins", "Insurer"), ("brk", "Securities firm"), ("am", "Asset manager"), ("pen", "Pension"), ("ind", "Individual")):
    r = screen("P02", "ty=" + ty)
    c = [x[1] for x in table(r, "Constraint lights")[1:]]
    port, goal = c[0].replace(" y", "").split(" / ")
    print(f"{name:<15}  {goal:>5}  {port:>5}   {table(r, 'Minimum variance vs')[1][1]}   {c[1]:<13} {c[2].split(' — ')[0]}")

print("\nP02 insurer, regime chosen by hand")
for g, name in ((0, "① Rates rising"), (1, "② Rates falling"), (4, "⑤ Spreads widening")):
    r = screen("P02", "ty=ins", f"rg={g}")
    c = [x[1] for x in table(r, "Constraint lights")[1:]]
    print(f"{name:<18} target {c[0].split(' / ')[1]}  vol {table(r, 'Minimum variance vs')[1][1]}  credit/cap {c[1]}")

KIND = ["KR aggregate 1", "KR aggregate 2", "KR short MSB", "KR CD rate", "SHY", "IEF", "AGG", "LQD (credit)"]   # kinds of the 8 candidates
print("\nP02 insurer weights (minimum variance)")
for k, x in zip(KIND, table(screen("P02", "ty=ins"), "Design result")[1:]):
    print(f"  {k:<14} duration {x[1]:<12} vol {x[2]:>5}  weight {x[4]:>6}")
