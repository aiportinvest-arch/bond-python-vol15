# Bond with warrants: diluted warrant + bond (textbook inputs only)
from math import exp, log, sqrt
from statistics import NormalDist
N = NormalDist().cdf

def bs_call(S, K=55, T=3, r=0.03, s=0.30):   # engine bsCall
    d1 = (log(S / K) + (r + s * s / 2) * T) / (s * sqrt(T))
    return S * N(d1) - K * exp(-r * T) * N(d1 - s * sqrt(T))

def bond(y):                       # 2% coupon, 3 years, annual pay
    return 2 / (1 + y) + 2 / (1 + y) ** 2 + 102 / (1 + y) ** 3

# existing shares, warrants (units of ten thousand shares), strike
n, m, K = 100, 20, 55
call, dil = bs_call(50), n / (n + m)
w = dil * call
print(f"Call {call:.3f} × {dil:.4f} = warrant {w:.3f}")
print(f"Bond {bond(0.04):.2f} total {bond(0.04) + w:.2f}",
      f"(bond discounted at risk-free 3% only: {bond(0.03):.2f})")
print(f"Breakeven stock price at maturity {K + w / dil:.1f}")
for s in (75, 100):
    after = (n * s + m * K) / (n + m)
    print(f"At maturity {s}: price after exercise {after:.2f},"
          f" payoff {after - K:.2f},"
          f" formula {dil * (s - K):.2f}")
print("Warrant count (in ten thousands of shares):"
      " factor only / iterated with warrant value")
for m2 in (0, 20, 50, 100):
    f = x = n / (n + m2) * call
    for _ in range(200):
        x = n / (n + m2) * bs_call(50 + m2 / n * x)
    print(f"  {m2}: {f:.2f} / {x:.2f}")
