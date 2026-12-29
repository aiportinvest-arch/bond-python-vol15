"""Ch. 38: rerun the engine tests and compare with the screen's file."""
import json, os, subprocess, sys
from collections import Counter
from pathlib import Path
R = os.environ.get("AIPORT_ROOT")
if not R:
    print("AIPORT_ROOT is not set. Read ch38/out/ instead.")
    sys.exit(2)
# The tests end by writing a results file. Intercept only that write.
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
print("Tests", new["total"], "mismatches", new["fail"],
      "| QuantLib", new["quantlib_total"],
      "mismatches", new["quantlib_fail"],
      "| exit", p.returncode)
print("Tests whose value differs from the screen's results file",
      sum(O.get(r["id"]) != r["got"] for r in X))

def kind(r):
    if r["id"][0] == "M": return "Direction"
    if r["src"].startswith(("Hull", "BCBS")):
        return "Book or regulator figure"
    if r["want"] == 1 and r["tol"] == 0: return "True/false"
    if r["want"] == 0: return "Identity (difference 0)"
    return "Separately derived value"
for k, n in Counter(map(kind, X)).most_common():
    print(f"  {k} {n}")
print("Book tests that use up most of their tolerance")
use = lambda r: abs(r["got"] - r["want"]) / r["tol"]
Y = [r for r in X if kind(r)[0] == "B" and r["tol"]]
for r in sorted(Y, key=use)[:-4:-1]:
    print(f"  {r['id']} {r['got']:.4f} vs {r['want']}"
          f" (tol {r['tol']}, {use(r):.0%})")
