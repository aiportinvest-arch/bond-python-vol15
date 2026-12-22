"""39장: 틀이 하는 일(재생 값, 부호)을 옮긴다."""
from math import floor

def play_values(lo, hi, step, default):
    """많아야 21칸, 처음 값은 맨 뒤로 보낸다."""
    n = max(1, floor((hi - lo) / step + 0.5))
    k = min(n, 20)
    v = [lo + floor(j * n / k + 0.5) * step
         for j in range(k + 1)]
    return [x for x in v if x != default] + [default]
for name, a in (("A01 충격(bp)", (-200, 200, 25, 100)),
                ("A24 상관(%)", (1, 90, 1, 15))):
    v = play_values(*a)
    print(name, f"{len(v)}장면 {len(v) / 5:.1f}초:", *v)

def signed(x, d):
    """반올림한 글자에 1~9 가 있을 때만 부호를 붙인다."""
    s = f"{abs(x):.{d}f}"
    if not any(c in "123456789" for c in s): return s
    return ("+" if x > 0 else "\u2212") + s
print("소박한 서식 → 틀의 서식")
for x in (0.0149, -0.00004, -7.785):
    print(f"  {x:+.4f} → {signed(x, 4)}")
