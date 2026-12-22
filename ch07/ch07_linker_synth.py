# 물가연동채와 손익분기 인플레이션(교재 입력만 쓴다)
def bond_price(c, y, T, f=2):      # 엔진 bondP 와 같은 식
    n = T * f
    cf = [100 * c / f] * (n - 1) + [100 * c / f + 100]
    return sum(x / (1 + y / f) ** k for k, x in enumerate(cf, 1))

def bei(nom, real):
    return (1 + nom) / (1 + real) - 1

real, nom, inf = 0.012, 0.037, 0.025
rv, be = bond_price(0.01, real, 10), bei(nom, real)
print(f"실질 {rv:.3f} 명목 {rv * 1.12:.3f} 손익분기 {be:.3%}")
print(f"원금 조정액 {100 * (1 + inf) ** 10 - 100:.1f}")
for i in (0.01, be, 0.025, 0.04):
    d = (1 + real) * (1 + i) - 1 - nom
    print(f"물가 {i:.2%}: 일반채 대비 {round(d * 100, 2) + 0.0:+.2f}%p")
print("실질 수익률이 1년 뒤 바뀌면(물가 2.5%, 1년 보유)")
for r1 in (0.012, 0.016, 0.020):
    end = (bond_price(0.01, r1, 9) + 1) * (1 + inf)
    now = bond_price(0.01, r1, 10)
    print(f"{r1:.1%}: 오늘 값 {now:.2f}, 1년 수익 {end / rv - 1:+.2%}")
