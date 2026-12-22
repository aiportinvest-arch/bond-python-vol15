# 해외채권 1년 수익의 세 조각(교재 입력만 쓴다)
BASE = dict(loc=0.0494, rk=0.028, rf=0.0395, b=-0.0040)

def calc(h, fx, loc, rk, rf, b):   # A05.js 의 calc
    hc = (rk + b - rf) * h
    fxe = fx * (1 - h)
    return hc, fxe, loc + hc + fxe

def p(x):
    return f"{round(x * 100, 2) + 0.0:+.2f}%"

hc, fxe, tot = calc(1.0, 0.0, **BASE)
print("헤지", p(hc), "환율", p(fxe), "합계", p(tot))
print("환율    헤지0%  50%  100%")
for fx in (-0.10, -0.05, 0.0, 0.05, 0.10):
    print(p(fx), *(p(calc(h, fx, **BASE)[2]) for h in (0, 0.5, 1)))

# 선물환 할인율과, 더하기 대신 곱하기로 쓴 값
fwd = (1 + 0.028 - 0.0040) / (1 + 0.0395) - 1
print(f"선물환 - 현물 {1300 * fwd:+.2f}원", p(fwd))
print("헤지 100%: 더하기", p(tot), "곱하기", p(1.0494 * (1 + fwd) - 1))
print("환율 -10%, 헤지 0%: 더하기", p(0.0494 - 0.1),
      "곱하기", p(1.0494 * 0.9 - 1))
for rk in (0.020, 0.028, 0.035, 0.0435, 0.050):
    hc, _, tot = calc(1, 0, **{**BASE, "rk": rk})
    print("원화 금리", p(rk), "헤지", p(hc), "합계", p(tot))
