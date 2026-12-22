# Q02 의 읽기 함수(parse)에 여러 모양의 줄을 넣어 본다.
# 화면은 21장의 ch21_screen_host.py 로 돌린다.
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

def parse(texts):  # 화면 파일의 parse 를 그대로 부른다
    r = subprocess.run([os.environ.get("NODE", "node"), "-e", JS,
                        rt.as_posix(), json.dumps(texts)],
                       capture_output=True, encoding="utf-8", check=True)
    return json.loads(r.stdout)

for tag, over in (("처음 값", {}), ("콜 행사 가정", {"call": "ex"})):
    k = " / ".join(map(str, screen(rt, "Q02", **over)["kpis"][:4]))
    print(f"[{tag}]", re.sub(r"\d+\.\d+", lambda m: f"{float(m[0]):.2f}", k))

CASES = [("쉼표", "가, 4, 3, 4, 1000"),
         ("탭과 %", "가\t4%\t3\t4%\t1000"),
         ("3,000 으로 끝", "가, 4, 3, 4, 3,000"),
         ("3,000 뒤에 칸", "가, 4, 3, 4, 3,000, 100, N, 0"),
         ("따옴표", '가, 4, 3, 4, "3,000"'),
         ("이름에 쉼표", "가, 나, 4, 3, 4, 1000"),
         ("액면 빠짐", "가, 4, 3, 4"),
         ("잔존 61년", "가, 4, 61, 4, 1000"),
         ("콜 5년", "가, 4, 10, 4, 1000, 100, N, 5")]
for (name, _), h in zip(CASES, parse([c[1] for c in CASES])):
    r = h["rows"][0] if h["rows"] else None
    print(f"  {name:10}", f"액면 {r['face']}, 매입가 {r['buy']}, 콜 {r['call']}"
          if r else "읽지 못한 줄로 센다")
h, = parse(["\n".join([CASES[0][1]] * 62)])
print(f"62줄: 읽음 {len(h['rows'])}, 오류 줄 {[e['n'] for e in h['errs']]}")
