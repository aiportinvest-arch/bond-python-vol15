# 신종·코코·순위별 스프레드의 식(교재 입력, 실제 종목 아님)
def pv(cfs, y):
    return sum(c / (1 + y) ** k for k, c in enumerate(cfs, 1))

def perp(pe, pd=0.0, y=0.055):     # A08.js 의 val
    late = 4.5 * (1 - pd)
    call = pv([5] * 4 + [105], y)
    ext = pv([5] * 5 + [late] * 24 + [late + 100], y)
    return call, ext, (1 - pe) * call + pe * ext

for pd in (0, 0.5):
    c, e, x = perp(0.3, pd)
    print(f"유예 {pd:.0%}: 콜 {c:.2f} 연장 {e:.2f} 기대 {x:.2f}"
          f" 콜 대비 {x - c:+.2f}")

plain = pv([7] * 4 + [107], 0.06)  # 코코: 전액 상각
print("코코", *(f"{p:.0%} {(1 - p) * plain:.2f}"
               for p in (0, 0.05, 0.10, 0.20)))
print("순위", *(f"회수 {r:.0%} {0.02 * (1 - r) * 1e4:.0f}bp"
               for r in (0.6, 0.4, 0.2)))

def stack(lam=0.015, rb=0.25, pe=0.40, pt=0.05):   # A16.js 의 sp
    a, b = lam * 0.4, lam * (1 - rb)
    c = b + pe * 0.012
    d = c + pt * 0.7 * max(lam, 0.005) * 8
    return [f"{x * 1e4:.1f}" for x in (a, b, c, d)]

print("네 층(bp): 선순위 후순위 신종 코코")
for name, k in [("처음 값", {}), ("위험률 3%", {"lam": 0.03}),
                ("후순위 회수 0%", {"rb": 0.0}),
                ("연장 0%", {"pe": 0.0}), ("트리거 20%", {"pt": 0.2}),
                ("위험률 0.2%", {"lam": 0.002})]:
    print(f"  {name}:", *stack(**k))
