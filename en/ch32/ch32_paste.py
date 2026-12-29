# Feed lines of various shapes to the reader function (parse) of Q02.
# The screen is run with ch21_screen_host.py from chapter 21.
import json, os, re, subprocess, sys
from pathlib import Path
HERE = Path(__file__).resolve().parent
sys.path[:0] = [str(HERE), str(HERE.parent / "ch21")]
from ch21_screen_host import root, screen

rt = root("ch32_paste")
JS = """const src = require("fs").readFileSync(
  process.argv[1] + "/site/assets/screens/Q02.js", "utf8");
const UI = { mount() {}, Sel() {}, R() {} };
const parse = new Function("FIUI", src + ";return parse")(UI);
console.log(JSON.stringify(JSON.parse(process.argv[2]).map(parse)));"""

def parse(texts):  # call the screen file's own parse as is
    r = subprocess.run([os.environ.get("NODE", "node"), "-e", JS,
                        rt.as_posix(), json.dumps(texts)],
                       capture_output=True, encoding="utf-8",
                       check=True)
    return json.loads(r.stdout)

for tag, over in (("Initial values", {}),
                  ("Call exercised", {"call": "ex"})):
    k = " / ".join(map(str, screen(rt, "Q02", **over)["kpis"][:4]))
    print(f"[{tag}]",
          re.sub(r"\d+\.\d+", lambda m: f"{float(m[0]):.2f}", k))

CASES = [("Commas", "A, 4, 3, 4, 1000"),
         ("Tabs and %", "A\t4%\t3\t4%\t1000"),
         ("Ends in 3,000", "A, 4, 3, 4, 3,000"),
         ("Fields after 3,000", "A, 4, 3, 4, 3,000, 100, N, 0"),
         ("Quotes", 'A, 4, 3, 4, "3,000"'),
         ("Comma in name", "A, B, 4, 3, 4, 1000"),
         ("Face missing", "A, 4, 3, 4"),
         ("61 y left", "A, 4, 61, 4, 1000"),
         ("Call 5 y", "A, 4, 10, 4, 1000, 100, N, 5")]
for (name, _), h in zip(CASES, parse([c[1] for c in CASES])):
    r = h["rows"][0] if h["rows"] else None
    print(f"  {name:18}",
          f"face {r['face']}, buy price {r['buy']}, call {r['call']}"
          if r else "counted as an unreadable line")
h, = parse(["\n".join([CASES[0][1]] * 62)])
print(f"62 lines: read {len(h['rows'])},"
      f" error lines {[e['n'] for e in h['errs']]}")
