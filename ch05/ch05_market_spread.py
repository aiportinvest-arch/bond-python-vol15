# 5장: 실제 스프레드에서 위험률을 되풀어 화면과 맞춘다.
import json, os, subprocess, sys
from pathlib import Path
from ch05_hazard_price import P
if "AIPORT_ROOT" not in os.environ:
    print("AIPORT_ROOT 가 없다. out/ 의 출력을 읽는다.")
    sys.exit(2)
ROOT = Path(os.environ["AIPORT_ROOT"])
JS = r"""
const fs = require("fs"), R = process.argv[1], o = {}; let S, rows;
const rd = f => fs.readFileSync(R + "/site/" + f, "utf8");
global.FI = require(R + "/site/assets/fi-engine.js");
global.FIUI = { mount: s => { S = s; } };
new Function(rd("assets/screens/A04.js"))();
const ds = {};
for (const k of S.data)
  ds[k] = JSON.parse(rd(`data/${k}.json`));
const n = (x, d = 2) => x.toFixed(d);
const pct = (x, d) => n(x * 100, d) + "%";
const e = () => "", table = (h, r) => { rows = r; return ""; };
const F = { n, pct, spct: pct, bp: x => n(x * 1e4, 0) };
const ctx = { F, ds, t: k => k, T: x => x[0], LANG: "ko",
  charts: { line: e, bars: e, cols: e, table } };
const v = {}; for (const i of S.inputs) v[i.id] = i.value;
for (const pre of ["custom", "aa", "bbb"]) {
  const r = S.render({ ...v, pre }, ctx);
  o[pre] = { price: r.kpis[1][1], rows };
}
console.log(JSON.stringify(o));
"""
def load(f): return json.loads((ROOT / f).read_bytes())
r = subprocess.run(
    [os.environ.get("NODE", "node"), "-e", JS, str(ROOT)],
    stdout=subprocess.PIPE, encoding="utf-8", check=True)
scr = json.loads(r.stdout)
D = load("site/data/fi_spread_kr.json")["data"]
s = D["series"]; now = {k: s[k][-1][1] for k in ("aa", "bbb", "ktb3")}
print(s["aa"][-1][0], now)

def ann(c, y, T):
    return sum((c + (k == T)) / (1 + y) ** k for k in range(1, T + 1))
def hold(c, y1): return ann(c, y1, 2) + c - 1  # 1년 뒤에 판다
print("등급  스프레드 위험률  가격(화면)   +100bp  비기는 폭(화면)")
for g, i in (("aa", 1), ("bbb", 2)):
    y, k, lo, hi = now[g] / 100, now["ktb3"] / 100, 0.0, .3
    lam = (y - k) / .6; p = P(lam); q = P(lam + 1 / 60) / p - 1
    for _ in range(60):
        m = (lo + hi) / 2
        lo, hi = (m, hi) if hold(y, y + m) > k else (lo, m)
    print(f"{g.upper()}- {(y - k) * 1e4:>7.1f}bp{lam:>7.2%}{p:>8.3f}"
          f"({scr[g]['price']}){q:>+8.2%}{lo * 1e4:>7.1f}"
          f"({scr['custom']['rows'][i][5]})")
x = now["aa"] - now["ktb3"]
print("회수율 0·40·60%일 때 AA- 위험률:",
      *(f"{x / (1 - R):.2f}%" for R in (0, .4, .6)))
print("AA-의 남는 프리미엄(bp): 직접 입력",
      scr["custom"]["rows"][1][4], "/ 프리셋", scr["aa"]["rows"][1][4])
k3 = {d[:7]: x for d, x in D["long"]["ktb3"]}
print("\n장기 월말 표본")
for g in ("aa", "bbb"):
    m = [((x - k3[d[:7]]) * 100, d[:7])
         for d, x in D["long"][g] if d[:7] in k3]
    x = (now[g] - now["ktb3"]) * 100
    rank = sum(a <= x for a, _ in m) / len(m)
    print(f"{g.upper()}- {len(m)}개월 {min(m)[0]:.0f}~{max(m)[0]:.0f}bp"
          f"(최대 {max(m)[1]}), 지금은 {rank:.0%} 분위")
