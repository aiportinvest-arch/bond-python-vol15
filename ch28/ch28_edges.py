"""28장 화면 코드(C11)를 node 로 실행해 경계 입력의 판정을 읽는다."""
import json, os, subprocess, sys

if not os.environ.get("AIPORT_ROOT"):
    print("사이트 소스가 없으면 "
          "ch28/out/ 의 출력 파일을 읽으면 된다.")
    sys.exit(2)
JS = r"""
const fs = require("fs"), I = (id, value) => ({ id, value });
let S, n = x => String(x), F = { n, sn: n, pct: n };
global.FIUI = { R: (i, l, a, b, s, v) => I(i, v),
                mount: d => S = d };
const f = process.env.AIPORT_ROOT
  + "/site/assets/screens/C11.js";
(0, eval)("(()=>{" + fs.readFileSync(f, "utf8") + "\n})()");
const t = k => Array.isArray(S.t[k]) ? S.t[k][0] : k;
const run = set => {
  const v = {}; let out;
  S.inputs.forEach(i => v[i.id] = i.value);
  const table = (h, r) => {
    out = out || r.map(x => x[3].v); return ""; };
  S.render(Object.assign(v, set),
    { F, t, LANG: "ko", charts: { bars: () => "", table } });
  return out;
};
const cs = JSON.parse(process.env.CASES);
console.log(JSON.stringify(cs.map(run)));
"""
CASES = {"처음 값": {}, "BBB 이하 10.0%": {"bbb": 10},
         "BBB 이하 7.5%": {"bbb": 7.5}, "경고 기준 90%": {"warn": 90},
         "듀레이션 3.4년": {"dur": 3.4}, "듀레이션 6.6년": {"dur": 6.6},
         "BBB 비중·한도 0%": {"bbb": 0, "bbbL": 0}}
env = dict(os.environ, CASES=json.dumps(list(CASES.values())))
out = subprocess.check_output(
    [os.environ.get("NODE", "node"), "-e", JS], env=env)
print("듀레이션 / 발행사 / 계열 / BBB 이하")
for name, r in zip(CASES, json.loads(out)):
    print(" / ".join(r), "<-", name)
print("\n3.4 - 3 =", 3.4 - 3)
print("7 - 6.6 =", 7 - 6.6)
print("(7 - 3) * 0.1 =", (7 - 3) * 0.1)
