"""Ch. 39: count what 84 screens pass to the frame (FIUI.mount).
Only mount is intercepted; nothing is drawn."""
import json, os, subprocess, sys
from collections import Counter
from pathlib import Path
R = os.environ.get("AIPORT_ROOT")
if not R:
    print("AIPORT_ROOT is not set. Read ch39/out/ instead.")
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
print("Screens", len(X), "| input fields", len(I),
      f"| average per screen {len(I) / len(X):.1f}")
print("Input types", *Counter(i[0] for i in I).items())
m = sorted(X, key=lambda x: (-len(x["inp"]), x["id"]))
print("Screens with most inputs",
      *(f"{x['id']}({len(x['inp'])})" for x in m[:4]))
print("Playback: moves an input", cnt("play"),
      "| moves the date", cnt("rep"), "| none",
      sum(not x["play"] and not x["rep"] for x in X))
print("Screens with notice line on", cnt("note"),
      "| with delayed calculation", cnt("slow"))
F = Counter(f for x in X for f in x["data"])
print("Data files:", len(F), "in all, most opened first:")
print(*(f"  {f} {c}" for f, c in F.most_common(3)))
print("Screens that open without data",
      *(x["id"] for x in X if not x["data"]))
print("Initial values of same-name inputs (field count)")
# Korean text matched inside the site's input labels
W = {"\ud68c\uc218\uc728": "Recovery rate",
     "\ubb34\uc704\ud5d8\uae08\ub9ac": "Risk-free rate",
     "\uc0c1\uad00": "Correlation"}
for w, name in W.items():
    v = Counter(i[2] for i in I if w in i[1]
                and i[0] == "range")
    print(f"  {name}:", *(f"{k}({v[k]})" for k in sorted(v)))
