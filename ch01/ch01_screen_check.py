# 1장: 화면 코드(B01.js)와 맞추고 시장 규모를 읽는다.
import json, os, subprocess, sys
from pathlib import Path
from ch01_product_map import prices, NAME
if "AIPORT_ROOT" not in os.environ:
    print("AIPORT_ROOT 가 없다. out/ 의 출력을 읽는다.")
    sys.exit(2)
ROOT = Path(os.environ["AIPORT_ROOT"])
JS = r"""
const fs = require("fs"), R = process.argv[1]; let S;
const rd = f => fs.readFileSync(R + "/site/" + f, "utf8");
global.FI = require(R + "/site/assets/fi-engine.js");
global.FIUI = { mount: s => { S = s; } }; 
new Function(rd("assets/screens/B01.js"))();
const ds = {};
for (const k of S.data)
  ds[k] = JSON.parse(rd(`data/${k}.json`));
const n = (x, d = 2) => x.toFixed(d);
const p = (x, d) => n(x * 100, d) + "%";
const F = { n, pct: p, spct: p, bp: x => n(x * 1e4, 0) + " bp" };
const t = (k, o = {}) => String(S.t.ko[k] ?? k)
  .replace(/\{(\w+)\}/g, (_, a) => o[a] ?? "");
const charts = new Proxy({}, { get: () => () => "" });
const ctx = { F, ds, t, T: x => x ? x.ko : "", LANG: "ko",
  NAME: {}, href: () => "", charts };
const v = {}, out = {};
for (const i of S.inputs) v[i.id] = i.value;
for (const [prod] of S.inputs[0].opts) {
  const r = S.render({ ...v, prod }, ctx);
  const du = r.so.join(" ").match(/도 약 ([\d.]+)년/)[1];
  out[prod] = [r.kpis[0][1], du];
}
console.log(JSON.stringify(out));
"""
def load(f): return json.loads((ROOT / f).read_bytes())
r = subprocess.run(
    [os.environ.get("NODE", "node"), "-e", JS, str(ROOT)],
    stdout=subprocess.PIPE, encoding="utf-8", check=True)
scr = json.loads(r.stdout)
p, up, dn = prices(), prices(y=.0401), prices(y=.0399)
print("    화면    파이썬  민감도(화면)  다시 잰 값")
for k in p:
    base = 100 if k == "irs" else p[k]
    d = (dn[k] - up[k]) / base / 2e-4
    a, b = scr[k]; d = round(d, 2) + 0.0
    print(f"{a:>8}{p[k]:>10.3f}{b:>10}{d:>12.2f}  {NAME[k]}")

m = load("site/data/fi_market_map.json")
d, kd = m["data"], m["data"]["kinds"]
tot = sum(a["bal"] for a in kd.values())
print(f"\n{m['data_as_of']} {d['total']:,}종목 {tot / 1e12:,.1f}조 원")
print("   비중    종목 수  종목당(억 원)")
for k in ("국채", "금융채", "일반회사채"):
    b, n = kd[k]["bal"], kd[k]["n"]
    print(f"{b / tot:>7.1%}{n:>9,}{b / n / 1e8:>9,.0f}  {k}")
print(f"콜 {d['call']:,}종목, 풋 {d['put']:,}종목")
