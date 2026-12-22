# ch13_screen.py — A18 화면 파일을 node 로 돌려 파이썬 결과와 맞추고,
# 예탁결제원 잔액 자료를 다시 더한다.
import json, sys
from pathlib import Path

HERE = Path(__file__).resolve().parent
sys.path[:0] = [str(HERE), str(HERE.parent / "ch11")]
from ch11_screen import root, screen

ROOT = root("ch13/out/ch13_screen.txt")
print("[1] 입력: 조기상환 / 터치 / 손실 / 존속(년) / 기대수익")
for name, inp in {
        "처음 값": {}, "변동성 40%": dict(vol=40),
        "쿠폰 15%": dict(cpn=15),
        "스텝다운 0": dict(sd=0), "낙인 70%": dict(ki=70),
        "DLS": dict(kind="dls"),
        "경로 30,000": dict(np=30000)}.items():
    k = [x for _, x in screen(ROOT, "A18", **inp)["kpis"]]
    print(f"    {name}: " + " / ".join(k))
D = json.loads((ROOT / "site" / "data" / "fi_els.json")
               .read_text(encoding="utf-8"))
it = D["data"]["items"][0]
iss = D["data"]["issuers"]
print(f"[2] 예탁결제원 잔액({D['data_as_of']}), 증권사 {len(iss)}곳")
print("    합계 행 / 증권사 합 / 상위 5곳 몫 / 종목 수")
for k in ("els", "dls", "elb", "dlb"):
    v = sorted((i[k] for i in iss), reverse=True)
    print(f"    {k.upper()} {int(it[k + 'IssuRema']):,} /"
          f" {sum(v):,.0f} / {sum(v[:5]) / sum(v):.1%} /"
          f" {int(it[k + 'UnredSecncnt']):,}")
