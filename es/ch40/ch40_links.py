"""Capítulo 40: revisa los grupos del menú y los enlaces entre
pantallas relacionadas (rel)."""
import json, os, subprocess, sys
from collections import Counter
from pathlib import Path
R = os.environ.get("AIPORT_ROOT")
if not R:
    print("Falta AIPORT_ROOT. Consulte ch40/out/.")
    sys.exit(2)
# Nombres en español de los grupos del menú
GR = {"B": "Mercado y datos", "A": "Productos de renta fija",
      "C": "Gestión de riesgos", "D": "Cartera y desempeño",
      "P": "Diseño de cartera", "E": "Fundamentos y guía"}
JS = r"""
const fs = require("fs"), G = globalThis;
const S = process.argv[1] + "/site/assets/";
const run = p =>
  new Function(fs.readFileSync(S + p, "utf8"))();
G.window = G; G.location = { search: "" };
G.document = { getElementById: () => null };
G.FI = require(S + "fi-engine.js");
G.FIC = require(S + "fi-core.js"); run("fi-ui.js");
const U = G.FIUI, rel = {};
U.mount = d => { rel[d.id] = d.rel || []; };
for (const f of fs.readdirSync(S + "screens").sort())
  run("screens/" + f);
console.log(JSON.stringify([rel, U.NAV.map(([g, l]) =>
  [g, l.map(x => x[0])])]));
"""
NODE = os.environ.get("NODE", "node")
p = subprocess.run([NODE, "-e", JS, R], text=True,
                   capture_output=True, encoding="utf-8")
rel, nav = json.loads(p.stdout)
for g, ids in nav:
    print(f"  {GR.get(g, g)} {len(ids)}:",
          *(i for i in ids if i[0] != g))
E = {(a, b): 1 for a in rel for b in rel[a]}
inn = Counter(b for _, b in E)
print("Enlaces", len(E), "| Enlaces a pantallas inexistentes",
      sum(b not in rel for _, b in E), "| Pares recíprocos",
      sum((b, a) in E for a, b in E) // 2)
print("Pantallas más enlazadas",
      *(f"{k}({v})" for k, v in inn.most_common(5)))
print("Pantallas a las que ninguna enlaza",
      *(i for i in rel if not inn[i]))
for s in ("A01", "D06", "Q13"):   # alcanzables solo por enlaces
    seen = {s}; q = [s]
    while q:
        new = set(rel[q.pop()]) - seen
        seen |= new; q += new
    print(f"Pantallas alcanzables desde {s}: {len(seen)}")
