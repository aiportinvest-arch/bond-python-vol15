# 네 화면을 실행하고 스프레드 표본과 종목 수를 센다
from ch08_host import load, screen
for sid, name, o in [
        ("A08", "처음 값", {}), ("A08", "이자 유예 50%", {"pd": 50}),
        ("A09", "처음 값", {}), ("A15", "처음 값", {}),
        ("A15", "CET1 11%", {"tg": "cet1"}),
        ("A15", "CET1 7%", {"tg": "cet1", "cet": 7}),
        ("A16", "처음 값", {})]:
    k = screen(sid, **o)[0]
    print(sid, name + ":", *(f"{a}={b}" for a, b in k.items()))
print("A16 실제 위험률별 초과손익: 선순위 | 후순위 | 신종 | 코코")
for row in screen("A16")[1]:
    print("  ", " | ".join(row))

s = load("fi_spread_kr")["series"]
k3 = dict(s["ktb3"])
x = [(v - k3[d]) * 100 for d, v in s["bbb"] if v and k3.get(d)]
ch = [x[i] - x[i - 60] for i in range(60, len(x))]
print(f"BBB- 스프레드 {len(x)}일: {min(x):.0f}~{max(x):.0f}bp,",
      f"60일 최대 확대 {max(ch):.0f}bp,",
      f"넓어진 구간 {sum(c > 0 for c in ch) / len(ch):.0%}")
mm = load("fi_market_map")
print("이름에 신종", mm["names"]["신종"], "조건부", mm["names"]["조건부"])
