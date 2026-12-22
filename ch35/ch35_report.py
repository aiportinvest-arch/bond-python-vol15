# D08 성과 보고서의 표를 다시 만들고 연환산 규칙을 바꿔 본다.
import sys
from pathlib import Path
from statistics import stdev
HERE = Path(__file__).resolve().parent
sys.path[:0] = [str(HERE), str(HERE.parent / "ch31")]
from ch31_etf_data import load, root
from ch35_fee_synth import cum, net

ES = load(root("ch35/out/ch35_report.txt"), "fi_etf_stats")
def monthly(s):  # 월말 가격 → 월 수익률
    m = {d[:7]: p for d, p in ES[s]}
    k = sorted(m)
    return [m[b] / m[a] - 1 for a, b in zip(k, k[1:])]

def per(r, m, always=False):  # 1년 이상만 연환산
    t = cum(r[-m:])
    return (1 + t) ** (12 / m) - 1 if always or m >= 12 else t

f, b = monthly("LQD"), monthly("AGG"); N = len(f)
print(f"월 수익률 {N}개, 마지막 가격일 {ES['LQD'][-1][0]}")
print("보수 0 / 24 / 48.5bp, AGG, 48.5bp 뒤의 차이, 변동성")
for m in (6, 12, 24, N):
    r = [per(net(f, x, 12), m) for x in (0, 24, 48.5)]
    vol = stdev(net(f, 48.5, 12)[-m:]) * 12 ** .5
    print(f"{m:2d}개월", *(f"{x:+.2%}" for x in r), "|",
          f"{per(b, m):+.2%} {r[2] - per(b, m):+.2%} {vol:.2%}")
r = net(f, 48.5, 12)
print(f"6개월을 연환산하면 {per(r, 6):+.2%} → {per(r, 6, True):+.2%}")
d = [cum(r[i:i + 12]) - cum(b[i:i + 12]) for i in range(N - 11)]
print(f"12개월 구간 {len(d)}개 중 {sum(x > 0 for x in d)}개 앞섬,"
      f" {min(d) * 100:+.2f} ~ {max(d) * 100:+.2f}%p")
