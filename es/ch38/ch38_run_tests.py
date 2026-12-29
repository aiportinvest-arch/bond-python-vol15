"""Capítulo 38: vuelve a ejecutar las pruebas del motor y las
compara con los resultados que lee la pantalla."""
import json, os, subprocess, sys
from collections import Counter
from pathlib import Path
R = os.environ.get("AIPORT_ROOT")
if not R:
    print("Falta AIPORT_ROOT. Consulte ch38/out/.")
    sys.exit(2)
# Al final, las pruebas escriben un archivo con los resultados.
# Solo se intercepta esa escritura.
JS = r"""
const fs = require("fs"); let txt = "";
fs.writeFileSync = (p, s) => { txt = s; };
console.log = () => {};
process.on("exit", () => fs.writeSync(1, txt));
require(process.argv[1] + "/test/engine.test.js");
"""
NODE = os.environ.get("NODE", "node")
p = subprocess.run([NODE, "-e", JS, R], text=True,
                   capture_output=True, encoding="utf-8")
new = json.loads(p.stdout); X = new["results"]
old = json.loads((Path(R) / "site/data/fi_tests.json")
                 .read_text(encoding="utf-8"))
O = {r["id"]: r["got"] for r in old["results"]}
print("Pruebas", new["total"], "no coinciden", new["fail"],
      "| QuantLib", new["quantlib_total"],
      "no coinciden", new["quantlib_fail"],
      "| salida", p.returncode)
print("Pruebas con valor distinto al del archivo de la pantalla",
      sum(O.get(r["id"]) != r["got"] for r in X))

def kind(r):
    if r["id"][0] == "M": return "dirección"
    if r["src"].startswith(("Hull", "BCBS")):
        return "cifra de manual o documento regulatorio"
    if r["want"] == 1 and r["tol"] == 0: return "verdadero/falso"
    if r["want"] == 0: return "identidad (diferencia 0)"
    return "valor obtenido por separado"
for k, n in Counter(map(kind, X)).most_common():
    print(f"  {k} {n}")
print("Pruebas de manual que más tolerancia consumen")
use = lambda r: abs(r["got"] - r["want"]) / r["tol"]
# "c" es la inicial de "cifra de manual o documento regulatorio"
Y = [r for r in X if kind(r)[0] == "c" and r["tol"]]
for r in sorted(Y, key=use)[:-4:-1]:
    print(f"  {r['id']} {r['got']:.4f} frente a {r['want']}"
          f" (tolerancia {r['tol']}, {use(r):.0%})")
