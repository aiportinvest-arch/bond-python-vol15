# 보수를 빼는 방법과 보수 정의를 견준다(가정한 수익).
def cum(r):
    v = 1
    for x in r: v *= 1 + x
    return v - 1

def net(r, bp, ppy):  # fi-core.js net: 곱셈
    k = (1 - bp / 1e4) ** (1 / ppy)
    return [(1 + x) * k - 1 for x in r]

def main():
    CASE = {"매달 같은 6%": [1.06 ** (1 / 12) - 1] * 12,
            "+5%, −4% 반복": [.05, -.04] * 6}
    for name, r in CASE.items():
        g, f = cum(r), .00485
        each = cum([x - f / 12 for x in r])
        print(f"{name}: 보수 전 {g:.4%}, 48.5bp 뒤")
        print(f"  곱셈 {cum(net(r, 48.5, 12)):.4%}, 매달 뺄셈"
              f" {each:.4%}, 연말 뺄셈 {g - f:.4%}")
    PART = dict(위탁=26.5, OCIO=8, 수탁=2, 사무=4, 거래=6, 기타=2)
    print("보수 정의의 합", sum(PART.values()), "bp")
    print("보수, 1년 −2.58%, 1년 +6%, 10년 동안 빠지는 몫")
    for bp in (0, 24, 48.5):
        k = 1 - bp / 1e4
        print(f"  {bp:4.1f}bp {.9742 * k - 1:+.2%}"
              f" {1.06 * k - 1:+.2%} {1 - k ** 10:.2%}")

if __name__ == "__main__":
    main()
