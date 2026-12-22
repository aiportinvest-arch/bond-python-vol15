"""30장 국면 판정(P01)을 실제 월말 자료로 다시 돌린다."""
import json, os, sys
from bisect import bisect_right
from pathlib import Path

if not os.environ.get("AIPORT_ROOT"):
    print("사이트 소스가 없으면 "
          "ch30/out/ 의 출력 파일을 읽으면 된다.")
    sys.exit(2)
DATA = Path(os.environ["AIPORT_ROOT"]) / "site/data"
load = lambda f: json.loads(
    (DATA / f).read_text("utf-8"))["data"]["long"]
CU, SK = load("fi_curves.json"), load("fi_spread_kr.json")
LG = load("fi_etf_stats.json")
i10, i2 = (1 + CU["tenors"].index(k) for k in ("10Y", "2Y"))
MS = [(r[0], r[i10], r[i2]) for r in CU["rows"]]
aa, k3 = ({d[:7]: x for d, x in SK[k]} for k in ("aa", "ktb3"))
NAMES = "①상승 ②하락 ③평탄 ④가팔라짐 ⑤스프레드 ⑥안정".split()

def price(sym, i):        # 그 달 말 이전의 마지막 주간 가격
    k = bisect_right([d for d, _ in LG[sym]], MS[i][0])
    return LG[sym][k - 1][1] if k else None

def ret(sym, i, j):
    a, b = price(sym, i), price(sym, j)
    return b / a - 1 if a else None

def judge(i, fl=25):
    m0, m1 = MS[i][0][:7], MS[i - 3][0][:7]
    dl = (MS[i][1] - MS[i - 3][1]) * 100
    sb = (MS[i][1] - MS[i][2]) * 100
    has = m0 in aa and m1 in aa
    sd = 100 * (aa[m0] - k3[m0] - aa[m1] + k3[m1]) if has else 0
    h, f = ret("HYG", i - 3, i), ret("IEF", i - 3, i)
    rh = 0 if h is None else (1 + h) / (1 + f) - 1
    out = [dl >= 50, dl <= -50, sb <= fl, sb >= 150,
           sd >= 30 or rh <= -0.05]
    return out + [not any(out)], (dl, sb, sd, rh * 100)

last = len(MS) - 1
FS = [judge(i)[0] for i in range(3, last + 1)]
val = judge(last)[1]
print(MS[-1][0], "10년 {:+.0f}bp, 기울기 {:+.0f}bp, "
      "AA- {:+.0f}bp, HYG/IEF {:+.1f}%".format(*val))
print(f"{len(FS)}개월, 겹친 달 {sum(sum(f) > 1 for f in FS)}")
print("국면 월수 | IEF 뒤 3개월 평균 / 최악 / 상승 (n)")
for r, name in enumerate(NAMES):
    xs = [ret("IEF", i, i + 3) for i, f in enumerate(FS, 3)
          if f[r] and i + 3 <= last and price("IEF", i)]
    n, up = len(xs), sum(x > 0 for x in xs)
    print(name, sum(f[r] for f in FS), f"| {sum(xs) / n:+.1%}"
          f" / {min(xs):+.1%} / {up / n:.0%} ({n})")
runs = sum(f[2] and not (j and FS[j - 1][2])
           for j, f in enumerate(FS))
print(f"③은 이어진 구간으로 세면 {runs}번")
for k in (0, 24, 25, 50):
    n = sum(judge(i, k)[0][2] for i in range(3, last + 1))
    print(f"기울기 기준 {k:>2}bp: ③ {n:>3}개월, 지금은",
          "③" if judge(last, k)[0][2] else "⑥")
