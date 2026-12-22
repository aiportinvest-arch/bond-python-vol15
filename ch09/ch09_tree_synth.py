# 전환사채 격자: 오름·내림·부도(엔진 cbTree 를 다시 쓴 것)
from math import exp, sqrt

def cb_tree(S0=50, sig=0.3, lam=0.01, r=0.05, T=0.75, n=3, ratio=2,
            call=113, rec=40, put=0, refix=0.0):
    dt = T / n
    u, a, e = exp(sig * sqrt(dt)), exp(r * dt), exp(-lam * dt)
    d, kc = 1 / u, 100 / ratio
    pu, pd = (a - d * e) / (u - d), (u * e - a) / (u - d)

    def conv(i, j):                # i 단계에서 j 번 오른 자리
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

def floor(**k):                    # 전환권·콜을 없앤 채권 가치
    return cb_tree(**{**k, "ratio": 1e-9, "call": 1e9})[0]

def sweep(name, key, xs):
    print(name, *(f"{x}→{cb_tree(**{key: x})[0]:.2f}" for x in xs))

if __name__ == "__main__":
    v, *p = cb_tree()
    print("오름·내림·부도 확률", *(f"{x:.4f}" for x in p))
    print(f"가치 {v:.3f} = 채권 {floor():.3f} + 옵션 {v - floor():.3f}")
    sweep("단계 수", "n", (3, 4, 6, 12, 60))
    sweep("변동성", "sig", (0.1, 0.3, 0.5))
    print("  옵션 가치", *(f"{cb_tree(sig=s)[0] - floor(sig=s):.2f}"
                          for s in (0.1, 0.3, 0.5)))
    sweep("위험률", "lam", (0, 0.01, 0.05, 0.10))
    sweep("콜", "call", (105, 113, 140))
    sweep("풋", "put", (95, 100, 105))
    sweep("주가", "S0", (25, 35, 50, 65))
    print("리픽싱 70%", *(f"{s}→{cb_tree(S0=s, refix=0.7)[0]:.2f}"
                        for s in (25, 35, 50, 65)))
