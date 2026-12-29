# Port of screen D04's Brinson and bond factor attributions.
# Benchmark weights and returns are the screen's fixed textbook values.
WB, RB = (.4, .4, .2), (.025, .045, .09)
NM = ("Govt", "Corporate", "Other")
dot = lambda a, b: sum(x * y for x, y in zip(a, b))

def brinson(wp, rp):  # allocation, selection, interaction by segment
    R = dot(WB, RB)
    rows = [((p - b) * (q - R), b * (r - q), (p - b) * (r - q))
            for p, b, r, q in zip(wp, WB, rp, RB)]
    return dot(wp, rp) - R, rows

def factor(ex, wp, dD=.5, dy=-20):  # twist 15%, butterfly 5%
    sh = -dD * dy / 1e4
    f = [sh, sh * .15, sh * .05, (wp[1] - WB[1]) * .01]
    return f + [ex - sum(f)]

show = lambda v: " ".join(f"{x + 0:+.3%}" for x in v)
if __name__ == "__main__":
    wp, rp = (.5, .3, .2), (.03, .05, .08)
    ex, rows = brinson(wp, rp)
    print(f"Benchmark {dot(WB, RB):.2%}, portfolio {dot(wp, rp):.2%}")
    print("Allocation, selection, interaction")
    for n, r in zip(NM, rows): print(show(r), n)
    s = [sum(c) for c in zip(*rows)]
    print(show(s), "Total")
    print(f"|alloc|  {abs(s[0]):.19f}\n|select| {abs(s[1]):.19f}")
    for n, r in zip(NM, rows): print(f"  {n:<9} selection {r[1]:+.19f}")
    print("Excess, allocation, selection, interaction")
    for nm, w, r in (("Other return 9%", wp, (.03, .05, .09)),
                     ("weights at benchmark", WB, rp),
                     ("returns at benchmark", wp, RB)):
        e, q = brinson(w, r)
        print(show([e] + [sum(c) for c in zip(*q)]), nm)
    print("Parallel, twist, butterfly, credit, residual")
    for dD, dy in ((.5, -20), (.5, 100), (0, -20)):
        print(show(factor(ex, wp, dD, dy)), f"{dD}y {dy:+d}bp")
