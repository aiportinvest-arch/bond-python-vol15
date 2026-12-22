# BW(A11)·EB(A12) 화면 실행, EB 의 신용 몫과 교환 확률
from math import exp, sqrt
from ch10_host import load, screen

def eb(S=50, lam=0.01, n=12, vol=0.3, r=0.05, T=0.75):
    dt = T / n                     # 9장 격자(교환비율 2, 콜 113)
    u, a, e = exp(vol * sqrt(dt)), exp(r * dt), exp(-lam * dt)
    d = 1 / u
    pu, pd = (a - d * e) / (u - d), (u * e - a) / (u - d)
    V = [max(2 * S * u ** (2 * j - n), 100) for j in range(n + 1)]
    P = [float(v > 100 + 1e-9) for v in V]   # 만기에 교환하는가
    for i in range(n - 1, -1, -1):
        for j in range(i + 1):
            c = pu * V[j + 1] + pd * V[j] + (1 - e) * 40
            V[j] = max(2 * S * u ** (2 * j - i),
                       min(113, c * exp(-r * dt)))
            P[j] = pu * P[j + 1] + pd * P[j]
    return V[0], P[0]

for sid, name, o in [
        ("A11", "처음 값", {}), ("A11", "비분리형", {"sp": "non"}),
        ("A11", "워런트 만기 5년", {"T": 5}),
        ("A12", "처음 값", {}), ("A12", "위험률 5%", {"lam": 5})]:
    k = screen(sid, **o)[0]
    print(sid, name + ":", *(f"{a}={b}" for a, b in k.items()))
print(f"파이썬 EB {eb()[0]:.3f}, 위험 없는 발행사 {eb(lam=0)[0]:.3f},",
      f"3단계 {eb(n=3)[0]:.3f}")
print("교환 확률:", *(f"{n}단계 {eb(n=n)[1]:.1%}" for n in (12, 201)))
for s in (30, 50, 70):
    print(f"주가 {s}, 위험률 0·5·10%:",
          *(f"{eb(s, x)[0]:.2f}" for x in (0, 0.05, 0.10)))
print("종목 수", load("fi_market_map")["mezz"])
