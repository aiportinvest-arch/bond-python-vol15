"""29장 교재형 사다리·바벨·불릿을 가상 액면 채권으로 만든다."""
import math

def price(c, y, T):   # 연 1회 이표, 액면 1
    return sum((c + (k == T)) / (1 + y) ** k
               for k in range(1, T + 1))

def risk(y, T):       # 수정 듀레이션, 볼록성
    pv = [(k, (y + (k == T)) / (1 + y) ** k)
          for k in range(1, T + 1)]
    return (sum(k * p for k, p in pv) / (1 + y),
            sum(k * (k + 1) * p for k, p in pv) / (1 + y) ** 2)

def compare(N, slope, tgt=3.0):
    ys = [0.035 + slope * math.log10(T) for T in range(1, N + 1)]
    ds, cs = zip(*(risk(y, T) for T, y in enumerate(ys, 1)))
    near = min(range(N), key=lambda i: abs(ds[i] - tgt))
    wl = (tgt - ds[0]) / (ds[-1] - ds[0])
    W = {"사다리": [1 / N] * N,
         "바벨": [1 - wl] + [0] * (N - 2) + [wl],
         "불릿": [float(i == near) for i in range(N)]}
    pl = {}
    for k, w in W.items():
        mix = lambda xs: sum(a * b for a, b in zip(w, xs))
        pl[k] = [mix([price(y, y + s, T) - 1
                      for T, y in enumerate(ys, 1)])
                 for s in (0.01, 0.02, -0.02)]
        print(f"{k:<4} {mix(ys):.2%}  {mix(ds):.2f}  {mix(cs):4.1f}"
              f"  {pl[k][0]:+.2%}")
    adv = (sum(pl["바벨"][1:]) - sum(pl["불릿"][1:])) * 50
    print(f"바벨 장기 비중 {wl:.0%}, "
          f"±200bp 평균 우위 {adv:+.2f}%p")

print("구조  수익률  듀레이션  볼록성  +100bp")
compare(5, 0.01)
print("최장 10년으로")
compare(10, 0.01)
