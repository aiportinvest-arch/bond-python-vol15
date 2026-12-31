# Ch. 2: match the screen code (A01.js) and the 1-year KTB hold table.
import json, os, subprocess, sys
from pathlib import Path
from ch02_price_at import price_at, risk
if "AIPORT_ROOT" not in os.environ:
    print("AIPORT_ROOT is not set. Read the output in out/.")
    sys.exit(2)
ROOT = Path(os.environ["AIPORT_ROOT"])
JS = r"""
const fs = require("fs"), R = process.argv[1], rows = []; let S;
const rd = f => fs.readFileSync(R + "/site/" + f, "utf8");
global.FI = require(R + "/site/assets/fi-engine.js");
global.FIC = require(R + "/site/assets/fi-core.js");
global.FIUI = { mount: s => { S = s; } };
new Function(rd("assets/screens/A01.js"))();
const ds = {};
for (const k of S.data)
  ds[k] = JSON.parse(rd(`data/${k}.json`));
const n = (x, d = 2) => x.toFixed(d);
const pct = (x, d) => n(x * 100, d) + "%";
const e = () => "", table = (h, r) => { rows.push(...r); return ""; };
const ctx = { F: { n, pct, spct: pct }, ds, t: k => k, LANG: "en",
  charts: { line: e, bars: e, cols: e, table } };
const v = {}; for (const i of S.inputs) v[i.id] = i.value;
const f = kind => S.render({ ...v, kind }, ctx).kpis.map(k => k[1]);
const kpis = f(v.kind), hold = rows.filter(r => r.length == 8);
console.log(JSON.stringify({ kpis, rows: hold,
  tw: f("twist")[6], fly: f("butterfly")[6] }));
"""
def load(f): return json.loads((ROOT / f).read_bytes())
r = subprocess.run(
    [os.environ.get("NODE", "node"), "-e", JS, str(ROOT)],
    stdout=subprocess.PIPE, encoding="utf-8", check=True)
scr = json.loads(r.stdout); P, md, cx = risk(.04)
mine = [P, 4, md * 1.02, md, cx, md * P / 1e4,
        (price_at(.05) / P - 1) * 100]
print("Screen", *scr["kpis"][:7])
print("Python", *(f"{x:.3f}" for x in mine))
print(f"Twist 100bp {scr['tw']}, butterfly 100bp {scr['fly']}")

def frac_p(c, y, T, f=2):  # coupon dates count back from maturity
    ts = [T - k / f for k in range(int(T * f + .999))]
    return sum(100 * (c / f + (t == T)) / (1 + y / f) ** (t * f)
               for t in ts)
def hold(c, y1, T):  # buy at yield c, sell one year later at y1
    p0 = frac_p(c, c, T)
    return (frac_p(c, y1, T - 1) + 100 * c - p0) / p0

kts = load("site/data/fi_krx.json")["data"]["kts"]
s = load("site/data/fi_spread_kr.json")["data"]["series"]
day = max(kts); M = (2, 3, 5, 10, 20, 30)
pts = [(.25, s["cd"][-1][1])]
pts += [(m, kts[day][str(m)]) for m in M]
def at(m):  # join the curve points with straight lines
    for (a, ya), (b, yb) in zip(pts, pts[1:]):
        if m <= b:
            return (ya + (yb - ya) * (m - a) / (b - a)) / 100
print(f"\nKorean Treasury bonds {day}")
print("Mat   Yield 1y ret(screen)   B/E(screen)    Exact")
for m, row in zip(M, scr["rows"]):
    y0, y1, lo, hi = at(m), at(m - 1), 0.0, .2
    r = hold(y0, y1, m); be = r / risk(y0, c=y0, T=m)[1]
    for _ in range(60):  # rate rise that makes the return zero
        x = (lo + hi) / 2
        lo, hi = (x, hi) if hold(y0, y1 + x, m) > 0 else (lo, x)
    print(f"{m:>3}{y0:>8.2%}{r:>8.2%}({row[5]}){be * 1e4:>6.0f}"
          f"({row[7]}){lo * 1e4:>7.0f}bp")
