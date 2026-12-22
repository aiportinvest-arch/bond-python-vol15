"""27장 선도 계약의 CVA. 네팅은 두 방식으로 잰다(교재 입력)."""
import math
from statistics import NormalDist

N = NormalDist().cdf
F0, K, RF, T, TS = 1600, 1500, 0.05, 2, (0.5, 1.5)

def exposure(strike=K, sig=0.20):   # 기대 노출 = 할인 x 블랙 콜
    out = []
    for t in TS:
        s = sig * math.sqrt(t)
        d1 = math.log(F0 / strike) / s + s / 2
        out.append(math.exp(-RF * T)
                   * (F0 * N(d1) - strike * N(d1 - s)))
    return out

def cva(ee, q=0.02, rec=0.30, cap=200):  # cap = 담보 임계치
    return sum(p * (1 - rec) * min(x, cap)
               for p, x in zip((q, 1.5 * q), ee))

ee, fnd = exposure(), (F0 - K) * math.exp(-RF * T)
base = cva(ee)
print("기대 노출", [round(x, 2) for x in ee])
print("부도 시 손실", [round(0.7 * x, 3) for x in ee])
print(f"무위험 {fnd:.2f} - CVA {base:.3f} = {fnd - base:.2f}")
print(f"부도 시 평균 손실 {base / 0.05:.2f}")
print(f"부도확률 2배      {cva(ee, q=0.04):.3f}")
print(f"회수율 0% / 60%   {cva(ee, rec=0):.3f} / {cva(ee, rec=0.6):.3f}")
lo, hi = (cva(exposure(sig=s)) for s in (0.1, 0.4))
print(f"변동성 10% / 40%  {lo:.3f} / {hi:.3f}")
for h in (200, 180, 130, 50, 0):
    print(f"담보 임계치 {h:>3}   {cva(ee, cap=h):.3f}")

flat = 25 * math.exp(-RF * T)       # 만기에 25를 내는 반대 거래
print(f"네팅, 화면 방식(평균에서 뺌)  {cva([x - flat for x in ee]):.3f}")
print(f"네팅, 행사가 1,525로 옮김   {cva(exposure(K + 25)):.3f}")
