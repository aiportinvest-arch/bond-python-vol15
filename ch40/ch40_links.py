"""40장: 목차의 무리와 관련 화면(rel) 고리를 점검한다."""
import json, os, subprocess, sys
from collections import Counter
from pathlib import Path
R = os.environ.get("AIPORT_ROOT")
if not R:
    print("AIPORT_ROOT 가 없습니다. ch40/out/ 을 읽으세요.")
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
    print(f"  {label} {len(ids)}:",
          *(i for i in ids if i[0] != g))
E = {(a, b): 1 for a in rel for b in rel[a]}
inn = Counter(b for _, b in E)
print("고리", len(E), "| 없는 화면으로 가는 고리",
      sum(b not in rel for _, b in E), "| 서로 가리키는 짝",
      sum((b, a) in E for a, b in E) // 2)
print("많이 걸린 화면",
      *(f"{k}({v})" for k, v in inn.most_common(5)))
print("아무도 가리키지 않는 화면",
      *(i for i in rel if not inn[i]))
for s in ("A01", "D06", "Q13"):   # 고리만 따라가 닿는 화면
    seen = {s}; q = [s]
    while q:
        new = set(rel[q.pop()]) - seen
        seen |= new; q += new
    print(f"{s} 에서 닿는 화면 {len(seen)}")
