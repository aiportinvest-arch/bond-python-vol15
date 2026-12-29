"""Cap. 39: cuenta los valores que 84 pantallas pasan al marco
(FIUI.mount). Solo intercepta mount; no dibuja nada."""
import json, os, subprocess, sys
from collections import Counter
from pathlib import Path
R = os.environ.get("AIPORT_ROOT")
if not R:
    print("Falta AIPORT_ROOT. Consulte ch39/out/.")
    sys.exit(2)
JS = r"""
const fs = require("fs"), G = globalThis;
const S = process.argv[1] + "/site/assets/";
const run = p =>
  new Function(fs.readFileSync(S + p, "utf8"))();
G.window = G; G.location = { search: "" };
G.document = { getElementById: () => null };
G.FI = require(S + "fi-engine.js");
G.FIC = require(S + "fi-core.js"); run("fi-ui.js");
const out = []; let f;
G.FIUI.mount = d => out.push({ id: d.id,
  data: d.data || [],
  play: !!d.play, note: d.prob !== false, slow: !!d.slow,
  rep: /player\(|replayPanel\(/.test(
    fs.readFileSync(S + "screens/" + f, "utf8")),
  inp: (d.inputs || []).map(x =>
    [x.type, G.FIUI.T(x.label), x.value]) });
for (f of fs.readdirSync(S + "screens"))
  run("screens/" + f);
console.log(JSON.stringify(out));
"""
NODE = os.environ.get("NODE", "node")
p = subprocess.run([NODE, "-e", JS, R], text=True,
                   capture_output=True, encoding="utf-8")
X = json.loads(p.stdout); I = [i for x in X for i in x["inp"]]
cnt = lambda k: sum(x[k] for x in X)
print("Pantallas", len(X), "| Campos de entrada", len(I),
      f"| Promedio por pantalla {len(I) / len(X):.1f}")
print("Tipos de entrada", *Counter(i[0] for i in I).items())
m = sorted(X, key=lambda x: (-len(x["inp"]), x["id"]))
print("Pantallas con más entradas",
      *(f"{x['id']}({len(x['inp'])})" for x in m[:4]))
print("Reproducción: mueve una entrada", cnt("play"),
      "| mueve la fecha", cnt("rep"), "| ninguna",
      sum(not x["play"] and not x["rep"] for x in X))
print("Pantallas con línea de aviso", cnt("note"),
      "| con cálculo diferido", cnt("slow"))
F = Counter(f for x in X for f in x["data"])
print("Archivos de datos:", len(F), "| los más abiertos:")
print(*(f"  {f} {c}" for f, c in F.most_common(3)))
print("Pantallas que abren sin datos",
      *(x["id"] for x in X if not x["data"]))
print("Valor inicial de entradas con el mismo nombre (campos)")
# Texto coreano buscado en las etiquetas de las pantallas:
# tasa de recuperación, tasa libre de riesgo, correlación
W = (("Tasa de recuperación", "\ud68c\uc218\uc728"),
     ("Tasa libre de riesgo", "\ubb34\uc704\ud5d8\uae08\ub9ac"),
     ("Correlación", "\uc0c1\uad00"))
for name, w in W:
    v = Counter(i[2] for i in I if w in i[1]
                and i[0] == "range")
    print(f"  {name}:", *(f"{k}({v[k]})" for k in sorted(v)))
