"""Capítulo 28: ejecuta con node el código de la pantalla (C11)
y lee el estado que resulta con entradas en el borde."""
import json, os, subprocess, sys

if not os.environ.get("AIPORT_ROOT"):
    print("Si no tiene el código fuente del sitio, "
          "lea los archivos de salida en ch28/out/.")
    sys.exit(2)
JS = r"""
const fs = require("fs"), I = (id, value) => ({ id, value });
let S, n = x => String(x), F = { n, sn: n, pct: n };
global.FIUI = { R: (i, l, a, b, s, v) => I(i, v),
                mount: d => S = d };
const f = process.env.AIPORT_ROOT
  + "/site/assets/screens/C11.js";
(0, eval)("(()=>{" + fs.readFileSync(f, "utf8") + "\n})()");
const t = k => Array.isArray(S.t[k]) ? S.t[k][2] : k;
const run = set => {
  const v = {}; let out;
  S.inputs.forEach(i => v[i.id] = i.value);
  const table = (h, r) => {
    out = out || r.map(x => x[3].v); return ""; };
  S.render(Object.assign(v, set),
    { F, t, LANG: "es", charts: { bars: () => "", table } });
  return out;
};
const cs = JSON.parse(process.env.CASES);
console.log(JSON.stringify(cs.map(run)));
"""
CASES = {"Valores iniciales": {}, "BBB o menor 10.0%": {"bbb": 10},
         "BBB o menor 7.5%": {"bbb": 7.5},
         "Nivel de alerta 90%": {"warn": 90},
         "Duración 3.4 años": {"dur": 3.4},
         "Duración 6.6 años": {"dur": 6.6},
         "Peso y límite BBB 0%": {"bbb": 0, "bbbL": 0}}
env = dict(os.environ, CASES=json.dumps(list(CASES.values())))
out = subprocess.check_output(
    [os.environ.get("NODE", "node"), "-e", JS], env=env)
print("Duración / Emisor / Grupo / BBB o menor")
for name, r in zip(CASES, json.loads(out)):
    print(" / ".join(r), "<-", name)
print("\n3.4 - 3 =", 3.4 - 3)
print("7 - 6.6 =", 7 - 6.6)
print("(7 - 3) * 0.1 =", (7 - 3) * 0.1)
