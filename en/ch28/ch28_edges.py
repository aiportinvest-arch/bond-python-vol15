"""Ch. 28: run the screen code (C11) in node, read edge-case statuses."""
import json, os, subprocess, sys

if not os.environ.get("AIPORT_ROOT"):
    print("Without the site source, "
          "read the output files in ch28/out/ instead.")
    sys.exit(2)
JS = r"""
const fs = require("fs"), I = (id, value) => ({ id, value });
let S, n = x => String(x), F = { n, sn: n, pct: n };
global.FIUI = { R: (i, l, a, b, s, v) => I(i, v),
                mount: d => S = d };
const f = process.env.AIPORT_ROOT
  + "/site/assets/screens/C11.js";
(0, eval)("(()=>{" + fs.readFileSync(f, "utf8") + "\n})()");
const t = k => Array.isArray(S.t[k]) ? S.t[k][1] : k;
const run = set => {
  const v = {}; let out;
  S.inputs.forEach(i => v[i.id] = i.value);
  const table = (h, r) => {
    out = out || r.map(x => x[3].v); return ""; };
  S.render(Object.assign(v, set),
    { F, t, LANG: "en", charts: { bars: () => "", table } });
  return out;
};
const cs = JSON.parse(process.env.CASES);
console.log(JSON.stringify(cs.map(run)));
"""
CASES = {"Initial values": {}, "BBB-and-below 10.0%": {"bbb": 10},
         "BBB-and-below 7.5%": {"bbb": 7.5},
         "Warning level 90%": {"warn": 90},
         "Duration 3.4y": {"dur": 3.4}, "Duration 6.6y": {"dur": 6.6},
         "BBB weight and limit 0%": {"bbb": 0, "bbbL": 0}}
env = dict(os.environ, CASES=json.dumps(list(CASES.values())))
out = subprocess.check_output(
    [os.environ.get("NODE", "node"), "-e", JS], env=env)
print("Duration / Issuer / Group / BBB-and-below")
for name, r in zip(CASES, json.loads(out)):
    print(" / ".join(r), "<-", name)
print("\n3.4 - 3 =", 3.4 - 3)
print("7 - 6.6 =", 7 - 6.6)
print("(7 - 3) * 0.1 =", (7 - 3) * 0.1)
