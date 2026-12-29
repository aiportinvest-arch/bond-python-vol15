# Compares ways to deduct fees and fee definitions (assumed returns).
def cum(r):
    v = 1
    for x in r: v *= 1 + x
    return v - 1

def net(r, bp, ppy):  # fi-core.js net: multiplicative
    k = (1 - bp / 1e4) ** (1 / ppy)
    return [(1 + x) * k - 1 for x in r]

def main():
    CASE = {"Same every month, 6%": [1.06 ** (1 / 12) - 1] * 12,
            "+5%, −4% alternating": [.05, -.04] * 6}
    for name, r in CASE.items():
        g, f = cum(r), .00485
        each = cum([x - f / 12 for x in r])
        print(f"{name}: before fees {g:.4%}, after 48.5bp")
        print(f"  multiply {cum(net(r, 48.5, 12)):.4%},"
              f" subtract monthly {each:.4%},"
              f" subtract at year-end {g - f:.4%}")
    PART = dict(manager=26.5, OCIO=8, custody=2, admin=4,
                trading=6, other=2)
    print("Sum of fee components", sum(PART.values()), "bp")
    print("Fee, 1y −2.58%, 1y +6%, share lost over 10y")
    for bp in (0, 24, 48.5):
        k = 1 - bp / 1e4
        print(f"  {bp:4.1f}bp {.9742 * k - 1:+.2%}"
              f" {1.06 * k - 1:+.2%} {1 - k ** 10:.2%}")

if __name__ == "__main__":
    main()
