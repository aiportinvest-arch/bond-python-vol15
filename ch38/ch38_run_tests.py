"""38장: 엔진 시험을 다시 돌려 화면이 읽는 결과와 견준다."""
import json, os, subprocess, sys
from collections import Counter
from pathlib import Path
R = os.environ.get("AIPORT_ROOT")
if not R:
    print("AIPORT_ROOT 가 없습니다. ch38/out/ 을 읽으세요.")
    sys.exit(2)
# 시험은 끝에 결과를 파일로 쓴다. 쓰기만 가로챈다.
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
print("시험", new["total"], "불일치", new["fail"],
      "| QuantLib", new["quantlib_total"],
      "불일치", new["quantlib_fail"],
      "| 종료", p.returncode)
print("화면의 결과 파일과 값이 달라진 시험",
      sum(O.get(r["id"]) != r["got"] for r in X))

def kind(r):
    if r["id"][0] == "M": return "방향"
    if r["src"].startswith(("Hull", "BCBS")):
        return "교재·감독 문서 숫자"
    if r["want"] == 1 and r["tol"] == 0: return "참·거짓"
    if r["want"] == 0: return "항등식(차이 0)"
    return "따로 구한 값"
for k, n in Counter(map(kind, X)).most_common():
    print(f"  {k} {n}")
print("허용 오차를 많이 쓴 교재 시험")
use = lambda r: abs(r["got"] - r["want"]) / r["tol"]
Y = [r for r in X if kind(r)[0] == "교" and r["tol"]]
for r in sorted(Y, key=use)[:-4:-1]:
    print(f"  {r['id']} {r['got']:.4f} 대 {r['want']}"
          f" (허용 {r['tol']}, {use(r):.0%})")
