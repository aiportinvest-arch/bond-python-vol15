# 시장 손익분기가 만들어진 방식, 화면 A07 의 가격과 캡
from ch07_host import load, screen
R, B = (dict(load("fi_tips")[k]) for k in ("DFII10", "T10YIE"))
nom = {r[0]: r[9] for r in load("fi_curves")["rows"]}
days = sorted(set(R) & set(B) & set(nom))
same = sum(round(nom[d] - R[d] - B[d], 2) == 0 for d in days)
print(f"국채 10년 - 실질 10년 = 손익분기: {same}/{len(days)}일")
d = days[-1]
m = ((1 + nom[d] / 100) / (1 + R[d] / 100) - 1) * 100
print(d, f"국채 {nom[d]} 실질 {R[d]} 손익분기 {B[d]} 나누기 {m:.2f}")
print("손익분기 범위", min(B.values()), max(B.values()),
      "마지막", list(B.items())[-1])

def frn(dm, slope=0.0, cap=9.9, shock=0.0, idx=0.03, mg=0.01):
    p = 0.0                        # 2년, 연 4회
    for k in range(8):
        r = min(idx + shock + slope * k / 4, cap)
        cf = (r + mg) * 25 + (100 if k == 7 else 0)
        p += cf / (1 + (idx + shock + dm) / 4) ** (k + 1)
    return p

print("설정: 화면 가격, 캡 가치 | 파이썬 가격")
for name, o, k in [
        ("처음 값", {}, {}),
        ("할인마진 1.5%", {"dm": 1.5}, {"dm": 0.015}),
        ("경로 +100bp", {"slope": 100}, {"slope": 0.01}),
        ("+캡 3.5%", {"slope": 100, "cap": 3.5},
         {"slope": 0.01, "cap": 0.035}),
        ("+변동성 50%", {"slope": 100, "cap": 3.5, "vol": 50},
         {"slope": 0.01, "cap": 0.035})]:
    s = screen("A07", **o)[0]
    py = frn(**{"dm": 0.01, **k})
    print(f"{name}: {s['price']}, {s['capv']} | {py:.3f}")
print(f"금리 +200bp 충격 뒤 가격 {frn(0.01, shock=0.02):.3f}")
