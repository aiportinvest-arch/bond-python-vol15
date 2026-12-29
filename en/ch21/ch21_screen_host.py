# Runs a screen file as is in node, without a browser.
# Only the screen frame (FIUI) is a stub; engine and data are the originals.
import json, os, subprocess, sys
from pathlib import Path

HOST = r"""
const [root, id, over] = process.argv.slice(1), fs = require("fs");
const rd = f => fs.readFileSync(root + "/site/" + f, "utf8");
global.FI = require(root + "/site/assets/fi-engine.js");
global.FIC = require(root + "/site/assets/fi-core.js");
global.document = { getElementById: () => null };
let S; const table = [], note = {}, ds = {}, v = {};
const any = f => new Proxy({}, { get: (_, k) => f(k) });
global.FIUI = { mount: s => { S = s; }, replayPanel: () => ({}),
  replayInit: () => {}, Sel: (id, l, o, value) => ({ id, value }),
  R: (id, l, a, b, c, value) => ({ id, value }) };
new Function(rd("assets/screens/" + id + ".js"))();
for (const k of S.data || []) ds[k] = JSON.parse(rd(`data/${k}.json`));
S.inputs.forEach(x => { v[x.id] = x.value; });
Object.assign(v, JSON.parse(over));
const ctx = { ds, LANG: "en", state: { i: 39 }, F: any(() => x => x),
  t: (k, a) => { if (a) note[k] = a; return k; },
  charts: any(k => (h, r) => { if (k === "table") table.push(r); return ""; }) };
if (S.init) S.init(ctx, () => {});
const kpis = S.render(v, ctx).kpis.map(k => k[1]);
console.log(JSON.stringify({ kpis, table, note }));
"""

def root(name):
    if "AIPORT_ROOT" not in os.environ:
        print("If you do not have the site source, "
              f"read {name[:4]}/out/{name}.txt instead.")
        sys.exit(2)
    return Path(os.environ["AIPORT_ROOT"])

def screen(rt, sid, **over):
    cmd = [os.environ.get("NODE", "node"), "-e", HOST,
           rt.as_posix(), sid, json.dumps(over)]
    r = subprocess.run(cmd, capture_output=True, encoding="utf-8", check=True)
    return json.loads(r.stdout)

if __name__ == "__main__":
    rt = root("ch21_screen_host")
    for over in ({"kind": "parallel"}, {"kind": "twist"},
                 {"kind": "butterfly"}, {"w30": 0}):
        D, CX, PL, gap, _ = screen(rt, "C01", **over)["kpis"]
        print(f"{D:.3f} {CX:5.1f} {PL:+.2%} {gap:+.2f}", over)
    print("End         2y    10y Port P&L   Equity")
    for _, d, d2, d10, pl, eq in screen(rt, "C01")["table"][0]:
        print(f"{d[:7]} {d2 * 1e4:+4.0f}bp {d10 * 1e4:+4.0f}bp"
              f" {pl['v']:+8.2%} {eq:+8.2f}")
