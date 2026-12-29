# Llama al render del JS de la pantalla con node, sin navegador
import json, os, subprocess, sys
from pathlib import Path
if "AIPORT_ROOT" not in os.environ:
    print("Si no tiene el código fuente del sitio,",
          "lea los archivos de salida en out/.")
    sys.exit(2)
ROOT = Path(os.environ["AIPORT_ROOT"])
JS = r"""
const fs = require("fs"), [root, id, over] = process.argv.slice(1);
const at = p => fs.readFileSync(root + "/site/" + p, "utf8");
const FI = require(root + "/site/assets/fi-engine.js"); let S;
const FIUI = { mount: o => { S = o; },
  R: (id, l, a, b, s, value) => ({ id, value }),
  Sel: (id, l, o, value) => ({ id, value }) };
new Function("FI", "FIUI", at(`assets/screens/${id}.js`))(FI, FIUI);
const n = (x, d) => Number(x).toFixed(d);
const sn = (x, d) => (x >= 0 ? "+" : "") + n(x, d);
const F = { n, sn, pct: (x, d) => n(x * 100, d) + "%",
  spct: (x, d) => sn(x * 100, d) + "%" };
const ds = {}, no = () => "", v = {};
for (const k of S.data) ds[k] = JSON.parse(at(`data/${k}.json`));
for (const i of S.inputs) v[i.id] = i.value;
const charts = { line: no, bars: no, cols: no,
  table: (h, r) => JSON.stringify(r) };
const r = S.render(Object.assign(v, JSON.parse(over)),
  { F, charts, ds, LANG: "es", t: k => k });
console.log(JSON.stringify([r.kpis.map(k => [k[0], k[1]]),
  r.panels.pop().html.split("<p")[0]]));
"""

def screen(sid, **over):   # → (dict de cifras clave, tabla aplicada)
    r = subprocess.run(
        [os.environ.get("NODE", "node"), "-e", JS,
         ROOT.as_posix(), sid, json.dumps(over)],
        capture_output=True, text=True, encoding="utf-8")
    if r.returncode:
        sys.exit(r.stderr)
    k, t = json.loads(r.stdout)
    return dict(k), json.loads(t)

def load(name):                 # un archivo de datos de site/data
    p = ROOT / "site/data" / f"{name}.json"
    return json.loads(p.read_text(encoding="utf-8"))["data"]

if __name__ == "__main__":
    for sid in ("A05", "A06", "A07", "A08", "A10", "A11"):
        print(sid, *screen(sid)[0].values())
