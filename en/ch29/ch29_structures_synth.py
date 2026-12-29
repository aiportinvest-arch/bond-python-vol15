"""Ch. 29: build the textbook ladder, barbell and bullet from
hypothetical par bonds."""
import math

def price(c, y, T):   # annual coupon, face value 1
    return sum((c + (k == T)) / (1 + y) ** k
               for k in range(1, T + 1))

def risk(y, T):       # modified duration, convexity
    pv = [(k, (y + (k == T)) / (1 + y) ** k)
          for k in range(1, T + 1)]
    return (sum(k * p for k, p in pv) / (1 + y),
            sum(k * (k + 1) * p for k, p in pv) / (1 + y) ** 2)

def compare(N, slope, tgt=3.0):
    ys = [0.035 + slope * math.log10(T) for T in range(1, N + 1)]
    ds, cs = zip(*(risk(y, T) for T, y in enumerate(ys, 1)))
    near = min(range(N), key=lambda i: abs(ds[i] - tgt))
    wl = (tgt - ds[0]) / (ds[-1] - ds[0])
    W = {"Ladder": [1 / N] * N,
         "Barbell": [1 - wl] + [0] * (N - 2) + [wl],
         "Bullet": [float(i == near) for i in range(N)]}
    pl = {}
    for k, w in W.items():
        mix = lambda xs: sum(a * b for a, b in zip(w, xs))
        pl[k] = [mix([price(y, y + s, T) - 1
                      for T, y in enumerate(ys, 1)])
                 for s in (0.01, 0.02, -0.02)]
        print(f"{k:<7}  {mix(ys):.2%}  {mix(ds):.2f}  {mix(cs):4.1f}"
              f"  {pl[k][0]:+.2%}")
    adv = (sum(pl["Barbell"][1:]) - sum(pl["Bullet"][1:])) * 50
    print(f"Barbell long-end weight {wl:.0%}, "
          f"average edge at ±200bp {adv:+.2f}pp")

print("Type     Yield  Dur.  Conv  +100bp")
compare(5, 0.01)
print("With the longest maturity at 10y")
compare(10, 0.01)
