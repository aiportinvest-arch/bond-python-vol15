"""Ch. 39: reproduce what the frame does (playback values, signs)."""
from math import floor

def play_values(lo, hi, step, default):
    """At most 21 steps; the initial value is moved to the end."""
    n = max(1, floor((hi - lo) / step + 0.5))
    k = min(n, 20)
    v = [lo + floor(j * n / k + 0.5) * step
         for j in range(k + 1)]
    return [x for x in v if x != default] + [default]
for name, a in (("A01 shock (bp)", (-200, 200, 25, 100)),
                ("A24 correlation (%)", (1, 90, 1, 15))):
    v = play_values(*a)
    print(name, f"{len(v)} scenes {len(v) / 5:.1f} s:", *v)

def signed(x, d):
    """Add a sign only if the rounded text has a digit 1-9."""
    s = f"{abs(x):.{d}f}"
    if not any(c in "123456789" for c in s): return s
    return ("+" if x > 0 else "\u2212") + s
print("Naive format → frame format")
for x in (0.0149, -0.00004, -7.785):
    print(f"  {x:+.4f} → {signed(x, 4)}")
