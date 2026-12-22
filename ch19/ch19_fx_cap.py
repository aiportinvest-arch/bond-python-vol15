# ch19_fx_cap.py - 실제 금리로 환헤지 수익(A30)을, 실제 엔진으로
# 캡·플로어(A37)를 구한다. 자료: 미국 재무부, KRX, 한국은행 ECOS 파생
import os, sys, json, subprocess
from pathlib import Path

if "AIPORT_ROOT" not in os.environ:
    print("사이트 소스가 없으면 ch19/out/ 의 출력 파일을 읽으면 된다.")
    sys.exit(2)
ROOT = Path(os.environ["AIPORT_ROOT"]).resolve()
def load(n):
    f = ROOT / "site/data" / f"fi_{n}.json"
    return json.loads(f.read_text(encoding="utf-8"))["data"]

ust, kts = load("curves")["rows"], load("krx")["kts"]
u, k = ust[-1][9], kts[max(kts)]["10"]
print(f"미국 10년 {u}% ({ust[-1][0]}), 국고 10년 {k}% ({max(kts)[4:6]}-{max(kts)[6:]})")
print("베이시스  1년 헤지 수익  헤지 미국채  국고채 대비")
for b in (-100, -40, 0):                  # 원화 2.80%, 달러 3.95%
    h = ((1 + 0.028 + b / 1e4) / 1.0395 - 1) * 100
    print(f"{b:>5}bp     {h:>+6.2f}%     {u+h:>5.2f}%"
          f"     {(u+h-k)*100:>+6.1f}bp")
gap = [(kts[d]["10"] - q[9]) * 100 for q in ust
       if (d := q[0].replace("-", "")) in kts
       and kts[d].get("10") is not None and q[9] is not None]
print(f"국고 - 미국: {min(gap):+.0f}~{max(gap):+.0f}bp, {len(gap)}거래일")

JS = """
const FI = require(process.argv[1]), F = .03, K = .035;
let cap = 0, flo = 0, an = 0, nor = 0;
for (let i = 1; i < 8; i++) {     // 2년, 분기. 첫 석 달은 뺀다
  const t = i / 4, a = Math.exp(-F * (t + .25)) / 4; an += a;
  cap += FI.blk(F, K, .25, t, a); flo += FI.blk(F, K, .25, t, a, false);
  nor += FI.bach(F, K, .008, t, a);
}
console.log(JSON.stringify([cap * 100, flo * 100, an, nor * 100,
  FI.irsPvTau(.045, .04), FI.asw(100) * 1e4]));
"""
eng = (ROOT / "site/assets/fi-engine.js").as_posix()
p = subprocess.run([os.environ.get("NODE", "node"), "-e", JS, eng],
                   capture_output=True, encoding="utf-8", check=True)
cap, flo, an, nor, irs, asw = json.loads(p.stdout)
print(f"\n엔진: 스왑 {irs:.4f}, 시가 100 자산스왑 {asw:.1f}bp")
print(f"캡 {cap:.4f} - 플로어 {flo:.4f} = {cap-flo:.4f}")
print(f"연금 {an:.4f} x (F-K) = {an*-0.5:.4f}, 정규 모형 캡 {nor:.4f}")
cd = load("spread_kr")["series"]["cd"][-1][1]
for x in (cd, cd + 1, cd + 2):            # 100억원 대출, 만원
    w = min(x, 3.5) + cap / 2
    print(f"CD {x:.2f}% -> 캡 포함 {w:.2f}%, 절감 {(x-w)*1e4:+,.0f}만원")
