# Convertible bond tree: up, down, default (rewrite of engine cbTree)
from math import exp, sqrt

def cb_tree(S0=50, sig=0.3, lam=0.01, r=0.05, T=0.75, n=3, ratio=2,
            call=113, rec=40, put=0, refix=0.0):
    dt = T / n
    u, a, e = exp(sig * sqrt(dt)), exp(r * dt), exp(-lam * dt)
    d, kc = 1 / u, 100 / ratio
    pu, pd = (a - d * e) / (u - d), (u * e - a) / (u - d)

    def conv(i, j):                # node at step i after j up moves
        s = S0 * u ** (2 * j - i)
        low = refix > 0 and s < kc
        return ratio * s * (kc / max(s, refix * kc) if low else 1)

    V = [max(conv(n, j), 100) for j in range(n + 1)]
    for i in range(n - 1, -1, -1):
        for j in range(i + 1):
            c = pu * V[j + 1] + pd * V[j] + (1 - e) * rec
            c = max(put, c * exp(-r * dt))
            V[j] = max(conv(i, j), min(call, c))
    return V[0], pu, pd, 1 - e

def floor(**k):                    # bond value, no conversion or call
    return cb_tree(**{**k, "ratio": 1e-9, "call": 1e9})[0]

def sweep(name, key, xs):
    print(name, *(f"{x}→{cb_tree(**{key: x})[0]:.2f}" for x in xs))

if __name__ == "__main__":
    v, *p = cb_tree()
    print("Up, down, default prob.", *(f"{x:.4f}" for x in p))
    print(f"Value {v:.3f} = bond {floor():.3f}",
          f"+ option {v - floor():.3f}")
    sweep("Steps", "n", (3, 4, 6, 12, 60))
    sweep("Volatility", "sig", (0.1, 0.3, 0.5))
    print("  Option value",
          *(f"{cb_tree(sig=s)[0] - floor(sig=s):.2f}"
            for s in (0.1, 0.3, 0.5)))
    sweep("Hazard rate", "lam", (0, 0.01, 0.05, 0.10))
    sweep("Call", "call", (105, 113, 140))
    sweep("Put", "put", (95, 100, 105))
    sweep("Stock price", "S0", (25, 35, 50, 65))
    print("Refixing 70%",
          *(f"{s}→{cb_tree(S0=s, refix=0.7)[0]:.2f}"
            for s in (25, 35, 50, 65)))
