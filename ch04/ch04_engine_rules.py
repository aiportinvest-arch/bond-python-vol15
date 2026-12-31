# 4장: 콜 함수 두 개를 견주고 국고채 3년 이력을 넣는다.
import json, os, subprocess, sys
from pathlib import Path
from ch04_tree_oas import tree, value
if "AIPORT_ROOT" not in os.environ:
    print("AIPORT_ROOT 가 없다. out/ 의 출력을 읽는다.")
    sys.exit(2)
ROOT = Path(os.environ["AIPORT_ROOT"])
JS = r"""
const R = process.argv[1], out = {};
const FI = require(R + "/site/assets/fi-engine.js");
for (const n of [10, 50, 100, 250]) {
  const t = FI.hoLeeTree(0.04, 0.01, 5, n);
  out[n] = [FI.treeBond(t), FI.treeCallableQL(t),
    FI.treeBond(t, 0.05, 100)];
}
out.any = FI.oasOf(FI.hoLeeTree(), 100) * 1e4;
console.log(JSON.stringify(out));
"""
def load(f): return json.loads((ROOT / f).read_bytes())
r = subprocess.run(
    [os.environ.get("NODE", "node"), "-e", JS, str(ROOT)],
    stdout=subprocess.PIPE, encoding="utf-8", check=True)
e = json.loads(r.stdout); b = tree()
ev = dict(call=100, every=True)
mine = value(b), value(b, call=100), value(b, **ev)
print("엔진(50단계)  ", *(f"{x:.6f}" for x in e["50"]))
print("파이썬(50단계)", *(f"{x:.6f}" for x in mine))
print("\n단계  일반 채권  연 1회 콜  매 단계 콜    차이")
for n in ("10", "50", "100", "250"):
    s, q, a = e[n]
    print(f"{n:>4}{s:>10.3f}{q:>10.3f}{a:>11.3f}", f"{q - a:.3f}")
ac = value(b, accrue=True, **ev)
print(f"매 단계 콜에 쌓인 이자를 얹으면 {ac:.3f}")
T = load("test/engine_js_result.json")
q = next(x for x in T["quantlib"] if x["id"] == "Q5")
print("시험 Q5: QuantLib", round(q["quantlib"], 6),
      "엔진(250단계)", round(q["ours"], 6))
print(f"시가 100, 매 단계 콜 규칙의 OAS {e['any']:.1f}bp")

kts = load("site/data/fi_krx.json")["data"]["kts"]
k3 = [kts[d]["3"] for d in sorted(kts) if kts[d].get("3")]
ch = [(y - x) * 100 for x, y in zip(k3, k3[60:])]
t = tree(.04 + min(ch) / 1e4)
print(f"\n국고채 3년 {len(k3)}거래일,",
      f"60거래일 변화 {min(ch):.1f}~{max(ch):+.1f}bp")
s, c = value(t) / mine[0], value(t, call=100) / mine[1]
print(f"최대 하락이면 일반 {s - 1:+.2%}, 수의상환채 {c - 1:+.2%}")
