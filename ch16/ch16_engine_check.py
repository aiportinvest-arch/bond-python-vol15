# ch16_engine_check.py - 실제 엔진을 node 로 불러 처음 값, 적분점 수,
# 손실의 보존(모든 층의 합 = 풀)을 확인한다.
import os, sys, json, subprocess
from pathlib import Path

if "AIPORT_ROOT" not in os.environ:
    print("사이트 소스가 없으면 ch16/out/ 의 출력 파일을 읽으면 된다.")
    sys.exit(2)
ROOT = Path(os.environ["AIPORT_ROOT"]).resolve()
JS = """
const FI = require(process.argv[1]), GH = FI.GH;
const T = [[0,.03],[.03,.06],[.06,.09],[.09,.12],[.12,.22],[.22,.6]];
const run = rho => FI.trancheSpreads(T, 125, .4, rho, .0083, .035);
const bp = rho => run(rho).map(t => t.sp * 1e4);
const o = { base: bp(.15), peak: [], conv: [] };
for (let i = 5; i <= 60; i++) o.peak.push([bp(i / 100)[1], i]);
o.sum = run(.15).reduce((s, t, i) => s + t.C * (T[i][1] - T[i][0]), 0);
o.pool = FI.cdsLegs(.0083, .4, .035, 5, 4).prot;
for (const m of [20, 60, 120]) {  // 메모리 안에서만 적분점을 바꾼다
  const g = FI.gauher(m);
  GH.xs.splice(0, GH.xs.length, ...g.xs);
  GH.ws.splice(0, GH.ws.length, ...g.ws);
  o.conv.push([m, bp(.15)[1], bp(.6)[1], bp(.9)[1]]);
}
console.log(JSON.stringify(o));
"""
eng = (ROOT / "site/assets/fi-engine.js").as_posix()
p = subprocess.run([os.environ.get("NODE", "node"), "-e", JS, eng],
                   capture_output=True, encoding="utf-8", check=True)
o = json.loads(p.stdout)
print("엔진(bp):", " ".join(f"{x:,.1f}" for x in o["base"][:5]))
print(f"층별 손실의 합 {o['sum']:.8f}, 풀 손실 {o['pool']:.8f}")
s, i = max(o["peak"])
back = min(k for x, k in o["peak"] if k > i and x < o["base"][1])
print(f"3~6% 정점: 상관 {i}%에서 {s:.1f}bp, {back}%부터 처음 값 아래")
print("적분점  상관15%  상관60%  상관90%   (3~6% 층, bp)")
for m, *v in o["conv"]:
    print(f"{m:>5} " + "".join(f"{x:>9.1f}" for x in v))
