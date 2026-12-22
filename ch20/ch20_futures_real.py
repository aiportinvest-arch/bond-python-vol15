# ch20_futures_real.py - 실제 정산가로 베이시스(A34)와 상관(Q05)을 구한다.
# 자료: fi_krx.json(KRX 파생), fi_spread_kr.json(한국은행 ECOS 파생)
import os, sys, json
from datetime import date, datetime
from pathlib import Path
from statistics import correlation, mean

if "AIPORT_ROOT" not in os.environ:
    print("사이트 소스가 없으면 ch20/out/ 의 출력 파일을 읽으면 된다.")
    sys.exit(2)
def load(n):
    f = Path(os.environ["AIPORT_ROOT"]) / "site/data" / f"fi_{n}.json"
    return json.loads(f.read_text(encoding="utf-8"))["data"]

FUT, KTS = load("krx")["fut"], load("krx")["kts"]
cd = load("spread_kr")["series"]["cd"][-1][1] / 100
days = sorted(FUT); d = days[-1]
def fut(y, n):
    v = 1 / (1 + y / 2)
    return sum(2.5 * v**k for k in range(1, 2*n + 1)) + 100 * v**(2*n)

print(f"{d}, CD {cd*100:.2f}%, 1계약당 원")
print("선물  정산가  현물이론  총베이시스  화면캐리  수익률캐리")
for n in (3, 5, 10):
    ym, px, *_ = FUT[d][f"{n}년국채"]
    y, p0 = KTS[d][str(n)] / 100, fut(KTS[d][str(n)] / 100, n)
    end = date(int(ym[:4]), int(ym[4:6]), 18)     # 화면의 만기 가정
    t = (end - datetime.strptime(d, "%Y%m%d").date()).days / 365
    v = [(px - p0), (5 - p0 * cd) * t, p0 * (y - cd) * t]
    print(f"{n:>2}년  {px:.2f}  {p0:.2f}"
          + "".join(f"{x*1e6:>+10,.0f}" for x in v))
bs = [FUT[x]["3년국채"][1] - fut(KTS[x]["3"] / 100, 3) for x in days]
print(f"3년 총 베이시스 {len(bs)}거래일: {min(bs):+.2f}~{max(bs):+.2f},",
      f"평균 {mean(bs):+.2f}")

NM = ["3년국채", "5년국채", "10년국채", "30년국채"]
def rets(k, i):                           # i=1 정산가, 3 기초 현물가
    q = [(x, FUT[x][k][0], FUT[x][k][i]) for x in days]
    return {b[0]: b[2] / a[2] - 1
            for a, b in zip(q, q[1:]) if a[1] == b[1]}
for i, tag in ((1, "선물 정산가"), (3, "기초 현물가")):
    R = [rets(k, i) for k in NM]
    com = [x for x in days if all(x in q for q in R)]
    C = [[q[x] for x in com] for q in R]
    print(f"\n{tag} 일 수익률 상관({len(com)}거래일): 3·5·10·30년")
    for a in C:
        print("  " + "".join(f"{correlation(a, b):>6.2f}" for b in C))
print("거래가 있던 날:", ", ".join(
    f"{k} {mean(FUT[x][k][2] > 0 for x in days)*100:.0f}%" for k in NM))
