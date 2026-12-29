# Perp, CoCo and seniority spread formulas (textbook inputs, not
# real issues)
def pv(cfs, y):
    return sum(c / (1 + y) ** k for k, c in enumerate(cfs, 1))

def perp(pe, pd=0.0, y=0.055):     # val in A08.js
    late = 4.5 * (1 - pd)
    call = pv([5] * 4 + [105], y)
    ext = pv([5] * 5 + [late] * 24 + [late + 100], y)
    return call, ext, (1 - pe) * call + pe * ext

for pd in (0, 0.5):
    c, e, x = perp(0.3, pd)
    print(f"deferral {pd:.0%}: call {c:.2f} extended {e:.2f}"
          f" expected {x:.2f} vs call {x - c:+.2f}")

plain = pv([7] * 4 + [107], 0.06)  # CoCo: full write-down
print("CoCo", *(f"{p:.0%} {(1 - p) * plain:.2f}"
               for p in (0, 0.05, 0.10, 0.20)))
print("seniority", *(f"recovery {r:.0%} {0.02 * (1 - r) * 1e4:.0f}bp"
               for r in (0.6, 0.4, 0.2)))

def stack(lam=0.015, rb=0.25, pe=0.40, pt=0.05):   # sp in A16.js
    a, b = lam * 0.4, lam * (1 - rb)
    c = b + pe * 0.012
    d = c + pt * 0.7 * max(lam, 0.005) * 8
    return [f"{x * 1e4:.1f}" for x in (a, b, c, d)]

print("Four layers (bp): senior sub perp CoCo")
for name, k in [("start values", {}), ("hazard rate 3%", {"lam": 0.03}),
                ("sub recovery 0%", {"rb": 0.0}),
                ("extension 0%", {"pe": 0.0}),
                ("trigger 20%", {"pt": 0.2}),
                ("hazard rate 0.2%", {"lam": 0.002})]:
    print(f"  {name}:", *stack(**k))
