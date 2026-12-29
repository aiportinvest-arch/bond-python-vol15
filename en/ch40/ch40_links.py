"""Chapter 40: check the menu groups and the related-screen (rel)
links."""
import json, os, subprocess, sys
from collections import Counter
from pathlib import Path
R = os.environ.get("AIPORT_ROOT")
if not R:
    print("AIPORT_ROOT is not set. Read ch40/out/ instead.")
    sys.exit(2)
# English display names of the menu groups, by group code
GROUP = {"B": "Markets & data", "A": "Bond products",
         "C": "Risk management", "D": "Portfolio & performance",
         "P": "Portfolio design", "E": "Evidence & guide"}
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
  [g, U.C.g[g], l.map(x => x[0])])]));
"""
NODE = os.environ.get("NODE", "node")
p = subprocess.run([NODE, "-e", JS, R], text=True,
                   capture_output=True, encoding="utf-8")
rel, nav = json.loads(p.stdout)
for g, label, ids in nav:
    print(f"  {GROUP[g]} {len(ids)}:",
          *(i for i in ids if i[0] != g))
E = {(a, b): 1 for a in rel for b in rel[a]}
inn = Counter(b for _, b in E)
print("Links", len(E), "| links to missing screens",
      sum(b not in rel for _, b in E), "| mutual pairs",
      sum((b, a) in E for a, b in E) // 2)
print("Most linked screens",
      *(f"{k}({v})" for k, v in inn.most_common(5)))
print("Screens no one links to",
      *(i for i in rel if not inn[i]))
for s in ("A01", "D06", "Q13"):   # screens reached by links alone
    seen = {s}; q = [s]
    while q:
        new = set(rel[q.pop()]) - seen
        seen |= new; q += new
    print(f"Screens reached from {s}: {len(seen)}")
