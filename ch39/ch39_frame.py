"""39장: 84개 화면이 틀(FIUI.mount)에 넘기는 값을 센다.
mount 만 가로채고 그림은 그리지 않는다."""
import json, os, subprocess, sys
from collections import Counter
from pathlib import Path
R = os.environ.get("AIPORT_ROOT")
if not R:
    print("AIPORT_ROOT 가 없습니다. ch39/out/ 을 읽으세요.")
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
print("화면", len(X), "| 입력 칸", len(I),
      f"| 화면당 평균 {len(I) / len(X):.1f}")
print("입력 종류", *Counter(i[0] for i in I).items())
m = sorted(X, key=lambda x: (-len(x["inp"]), x["id"]))
print("입력이 많은 화면", *(f"{x['id']}({len(x['inp'])})"
                      for x in m[:4]))
print("재생: 입력을 움직임", cnt("play"), "| 날짜를 움직임",
      cnt("rep"), "| 없음",
      sum(not x["play"] and not x["rep"] for x in X))
print("알림 줄을 켠 화면", cnt("note"), "| 계산을 늦춘 화면",
      cnt("slow"))
F = Counter(f for x in X for f in x["data"])
print("자료 파일", len(F), "개, 많이 여는 순서:")
print(*(f"  {f} {c}" for f, c in F.most_common(3)))
print("자료 없이 여는 화면",
      *(x["id"] for x in X if not x["data"]))
print("같은 이름 입력의 처음 값(칸 수)")
for w in ("회수율", "무위험금리", "상관"):
    v = Counter(i[2] for i in I if w in i[1]
                and i[0] == "range")
    print(f"  {w}:", *(f"{k}({v[k]})" for k in sorted(v)))
