# D05 화면(벤치마크 대비)을 ETF 월말 가격으로 다시 구한다.
import sys
from pathlib import Path
from statistics import mean, stdev
HERE = Path(__file__).resolve().parent
sys.path[:0] = [str(HERE)] + [str(HERE.parent / d)
                              for d in ("ch21", "ch31")]
from ch21_screen_host import screen
from ch31_etf_data import load, root

rt = root("ch34/out/ch34_benchmark.txt")
ES = load(rt, "fi_etf_stats")

def monthly(sym):  # 월말 가격 → 월 수익률
    m = {d[:7]: p for d, p in ES[sym]}
    k = sorted(m)
    return {b: m[b] / m[a] - 1 for a, b in zip(k, k[1:])}

def cum(r):
    v = 1
    for x in r: v *= 1 + x
    return v - 1

def compare(w, bm, n=24, fee=24):
    R, B = {s: monthly(s) for s in w}, monthly(bm)
    ks = sorted(B)[-n:]
    g = [sum(x * R[s][k] for s, x in w.items()) for k in ks]
    cut = (1 - fee / 1e4) ** (1 / 12)
    p, b = [(1 + x) * cut - 1 for x in g], [B[k] for k in ks]
    e = [x - y for x, y in zip(p, b)]
    ex, te = mean(e) * 12, stdev(e) * 12 ** .5
    roll = [cum(p[i:i + 12]) - cum(b[i:i + 12])
            for i in range(n - 11)]
    return dict(p=cum(p), g=cum(g), b=cum(b), ex=ex, te=te,
                ir=ex / te if te > 0 else 0, roll=roll)

line = lambda q: (f"초과 {q['ex']:+.2%}, 추적오차 {q['te']:.2%},"
                  f" 정보비율 {q['ir']:.2f}")
W = {"IEF": .5, "LQD": .3, "HYG": .2}
r = compare(W, "AGG"); q = r["roll"]
print(f"24개월: 비용 후 {r['p']:+.2%}, 비용 전 {r['g']:+.2%},"
      f" AGG {r['b']:+.2%}")
print(f"12개월 구간 {len(q)}개 중 {sum(x > 0 for x in q)}개 앞섬,"
      f" {min(q) * 100:+.2f} ~ {max(q) * 100:+.2f}%p")
for n in (12, 24, 35): print(f"  {n}개월", line(compare(W, "AGG", n)))
for bm in ("BND", "IEF"): print(f"  대 {bm}", line(compare(W, bm)))
se = r["te"] / 2 ** .5  # 2년 표본
print(f"연 초과의 표준오차 {se:.2%} → t = {r['ex'] / se:.2f}")
print("IEF 100%를 IEF 와 비교")
for fee in (24, 1):
    q = compare({"IEF": 1}, "IEF", fee=fee)
    print(f"  보수 {fee}bp: 초과 {q['ex']:+.4%},"
          f" 추적오차 {q['te']:.5%}, 정보비율 {q['ir']:.2f}")
for tag, over in (("처음 값", {}), ("IEF 100%·IEF", dict(
        w1=100, w2=0, w3=0, bm="IEF"))):
    k = screen(rt, "D05", **over)["kpis"][3:6]
    print(f"[화면 {tag}]", line(dict(zip(("ex", "te", "ir"), k))))
