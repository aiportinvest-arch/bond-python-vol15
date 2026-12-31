# Capítulo 5: despeja la tasa de riesgo a partir de diferenciales
# reales y la compara con la pantalla.
import json, os, subprocess, sys
from pathlib import Path
from ch05_hazard_price import P
if "AIPORT_ROOT" not in os.environ:
    print("Falta AIPORT_ROOT. Consulte la salida guardada en out/.")
    sys.exit(2)
ROOT = Path(os.environ["AIPORT_ROOT"])
JS = r"""
const fs = require("fs"), R = process.argv[1], o = {}; let S, rows;
const rd = f => fs.readFileSync(R + "/site/" + f, "utf8");
global.FI = require(R + "/site/assets/fi-engine.js");
global.FIUI = { mount: s => { S = s; } };
new Function(rd("assets/screens/A04.js"))();
const ds = {};
for (const k of S.data)
  ds[k] = JSON.parse(rd(`data/${k}.json`));
const n = (x, d = 2) => x.toFixed(d);
const pct = (x, d) => n(x * 100, d) + "%";
const e = () => "", table = (h, r) => { rows = r; return ""; };
const F = { n, pct, spct: pct, bp: x => n(x * 1e4, 0) };
const ctx = { F, ds, t: k => k, T: x => x[2], LANG: "es",
  charts: { line: e, bars: e, cols: e, table } };
const v = {}; for (const i of S.inputs) v[i.id] = i.value;
for (const pre of ["custom", "aa", "bbb"]) {
  const r = S.render({ ...v, pre }, ctx);
  o[pre] = { price: r.kpis[1][1], rows };
}
console.log(JSON.stringify(o));
"""
def load(f): return json.loads((ROOT / f).read_bytes())
r = subprocess.run(
    [os.environ.get("NODE", "node"), "-e", JS, str(ROOT)],
    stdout=subprocess.PIPE, encoding="utf-8", check=True)
scr = json.loads(r.stdout)
D = load("site/data/fi_spread_kr.json")["data"]
s = D["series"]; now = {k: s[k][-1][1] for k in ("aa", "bbb", "ktb3")}
print(s["aa"][-1][0], now)

def ann(c, y, T):
    return sum((c + (k == T)) / (1 + y) ** k for k in range(1, T + 1))
def hold(c, y1): return ann(c, y1, 2) + c - 1  # vende al cabo de 1 año
print("Equil. = ampliación de equilibrio (pb); pant. = pantalla")
print("Cal.    Difer.   Tasa   Precio(pant.)"
      " +100 pb  Equil.(pant.)")
for g, i in (("aa", 1), ("bbb", 2)):
    y, k, lo, hi = now[g] / 100, now["ktb3"] / 100, 0.0, .3
    lam = (y - k) / .6; p = P(lam); q = P(lam + 1 / 60) / p - 1
    for _ in range(60):
        m = (lo + hi) / 2
        lo, hi = (m, hi) if hold(y, y + m) > k else (lo, m)
    print(f"{g.upper() + '-':<5}{(y - k) * 1e4:>7.1f}pb"
          f"{lam:>7.2%}{p:>8.3f}"
          f"({scr[g]['price']}){q:>+8.2%}{lo * 1e4:>7.1f}"
          f"({scr['custom']['rows'][i][5]})")
x = now["aa"] - now["ktb3"]
print("Tasa de riesgo AA- con recuperación de 0, 40 y 60%:",
      *(f"{x / (1 - R):.2f}%" for R in (0, .4, .6)))
print("Prima restante AA- (pb): manual",
      scr["custom"]["rows"][1][4], "/ preajuste",
      scr["aa"]["rows"][1][4])
k3 = {d[:7]: x for d, x in D["long"]["ktb3"]}
print("\nMuestra larga de fin de mes")
for g in ("aa", "bbb"):
    m = [((x - k3[d[:7]]) * 100, d[:7])
         for d, x in D["long"][g] if d[:7] in k3]
    x = (now[g] - now["ktb3"]) * 100
    rank = sum(a <= x for a, _ in m) / len(m)
    print(f"{g.upper()}- {len(m)} meses,"
          f" {min(m)[0]:.0f} a {max(m)[0]:.0f} pb"
          f" (máx. en {max(m)[1]}), hoy en el percentil {rank:.0%}")
