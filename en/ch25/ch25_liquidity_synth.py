# Port C04's liquidation days, impact, waiting risk and redemptions
# (all inputs are illustrative assumptions)
import math

# cash, government bonds, corporate bonds, structured products
PORT = [(5, 0), (30, 0.3), (40, 1), (25, 3)]
DUR, HL = 5, 5                      # duration, bid-ask spread (bp)

def imp(n, adv=50, pos=100):        # cost of selling pos/n per day
    return (HL / 2 + HL * math.sqrt(pos / n / adv)) / 1e4 * DUR

def wait(n):                        # the screen's approximation: √(n/3)
    return 1.65 * DUR * 5 / 1e4 * math.sqrt(n / 3)

def wait2(n):                       # sum when selling 1/n at each day end
    return wait(3) * math.sqrt(
        sum((k / n) ** 2 for k in range(1, n + 1)))

print("[1] Days: impact + waiting risk = total"
      " (total with exact waiting risk)")
for n in (1, 2, 3, 5, 10, 20):
    print(f"  {n:2d}d {imp(n):.3%} + {wait(n):.3%}"
          f" = {imp(n) + wait(n):.3%}"
          f"  ({imp(n) + wait2(n):.3%})")
print("[2] Daily volume (KRW 100 million): days and total at 20%"
      " participation\n    | unconstrained best days and total")
for adv in (50, 20, 10):
    f = lambda n: imp(n, adv) + wait(n)
    d = math.ceil(100 / (0.2 * adv) - 1e-9)
    o = min(range(1, 61), key=f)
    print(f"  {adv}  {d}d {f(d):.3%} | {o}d {f(o):.3%}"
          f" (sells {100 / o / adv:.0%} of volume per day)")
print("[3] Redemption: remaining mix / structured share"
      " / fire-sale cost\n    / loss to remaining investors")
for need in (10, 30, 50, 70, 90):
    left, cost, rem = [], 0.0, need
    for w, m in PORT:
        s = min(w, rem)
        rem, cost = rem - s, cost + s / 100 * m * imp(1)
        left.append(w - s)
    print(f"  {need}%  {left}  {left[3] / sum(left):.0%}  {cost:.3%}"
          f"  {cost / (1 - need / 100):.3%}")
