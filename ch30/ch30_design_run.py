"""30장 화면 코드(P01·P02)를 node 로 실행해 유형·국면을 바꾼 결론과 제약 표를 뽑는다."""
import json, os, subprocess, sys

if not os.environ.get("AIPORT_ROOT"):
    print("사이트 소스가 없으면 ch30/out/ 의 출력 파일을 읽으면 된다.")
    sys.exit(2)
NODE = os.environ.get("NODE", "node")
JS = r"""
const fs = require("fs"), R = process.env.AIPORT_ROOT + "/site/", [id, ...sets] = process.argv.slice(1);
global.FI = require(R + "assets/fi-engine.js"); global.FIC = require(R + "assets/fi-core.js");
let S; const n = (x, d = 2) => Number(x).toFixed(d), g = x => x > 0 ? "+" : "", no = () => "";
const F = { n, pct: (x, d = 2) => n(x * 100, d) + "%", spct: (x, d = 2) => g(x) + n(x * 100, d) + "%", sn: (x, d = 2) => g(x) + n(x, d) };
const row = x => x.map(c => c && c.v !== undefined ? c.v : c).join(" | ");
const heat = (r, c, f, o) => [["", ...c], ...r.map((x, i) => [x, ...c.map((_, j) => o.fmt(f(i, j)))])].map(row).join("\n") + "\n";
const charts = { line: no, cols: no, bars: no, heat, table: (h, r) => [h, ...r].map(row).join("\n") + "\n" };
const I = (id, value) => ({ id, value });
global.FIUI = { R: (i, l, a, b, s, v) => I(i, v), Sel: (i, l, o, v) => I(i, v), Chk: (i, l, v) => I(i, v), mount: d => S = d,
  replayInit: no, replayPanel: (c, k) => { c.state.i = k - 1; return { title: "", html: "" }; } };
(0, eval)("(()=>{" + fs.readFileSync(R + "assets/screens/" + id + ".js", "utf8") + "\n})()");
const ds = {}; (S.data || []).forEach(k => ds[k] = JSON.parse(fs.readFileSync(R + "data/" + k + ".json", "utf8")));
const tx = Array.isArray(S.t.lead) ? Object.fromEntries(Object.entries(S.t).map(([k, a]) => [k, a[0]])) : S.t.ko;
const v = {}; S.inputs.forEach(i => v[i.id] = i.value);
sets.forEach(s => { const [k, x] = s.split("="); v[k] = typeof v[k] === "string" ? x : +x; });
const t = (k, o) => (tx[k] ?? k).replace(/\{(\w+)\}/g, (m, q) => o && o[q] !== undefined ? o[q] : m);
const o = (S.calc || S.render).call(S, v, { t, tx, F, charts, ds, LANG: "ko", state: {} }), st = x => String(x).replace(/<[^>]+>/g, "");
console.log(JSON.stringify({ concl: st(o.concl), panels: o.panels.map(p => [st(p.title), st(p.html)]) }));
"""


def screen(name, *sets):
    p = subprocess.run([NODE, "-e", JS, name, *sets], capture_output=True, text=True, encoding="utf-8", check=True)
    return json.loads(p.stdout)


def table(r, key):
    return [x.split(" | ") for t, h in r["panels"] if key in t for x in h.split("\n") if " | " in x]


for sets in (["rg=US"], ["fl=20"], ["rg=KR"]):
    print("P01", *sets, "|", screen("P01", *sets)["concl"].split(". ")[0])

print("\nP02 유형      목표   포트   변동성   신용/상한      가장 큰 비중")
for ty, name in (("ins", "보험사"), ("brk", "증권사"), ("am", "운용사"), ("pen", "연기금"), ("ind", "개인")):
    r = screen("P02", "ty=" + ty)
    c = [x[1] for x in table(r, "제약 충족")[1:]]
    port, goal = c[0].replace("년", "").split(" / ")
    print(f"{name:<8}  {goal:>5}  {port:>5}   {table(r, '최소분산 대')[1][1]}   {c[1]:<13} {c[2].split(' — ')[0]}")

print("\nP02 보험사, 국면을 손으로 고르면")
for g, name in ((0, "① 금리 상승"), (1, "② 금리 하락"), (4, "⑤ 스프레드 확대")):
    r = screen("P02", "ty=ins", f"rg={g}")
    c = [x[1] for x in table(r, "제약 충족")[1:]]
    print(f"{name:<10} 목표 {c[0].split(' / ')[1]}  변동성 {table(r, '최소분산 대')[1][1]}  신용/상한 {c[1]}")

KIND = ["국내 종합채권 1", "국내 종합채권 2", "국내 단기통안채", "국내 CD금리형", "SHY", "IEF", "AGG", "LQD(신용)"]   # 후보 8개의 종류
print("\nP02 보험사 비중(최소분산)")
for k, x in zip(KIND, table(screen("P02", "ty=ins"), "비중표")[1:]):
    print(f"  {k:<12} 듀레이션 {x[1]:<12} 변동성 {x[2]:>5}  비중 {x[4]:>6}")
