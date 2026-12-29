# Compara formas de restar la comisión y sus definiciones
# (rendimientos supuestos).
def cum(r):
    v = 1
    for x in r: v *= 1 + x
    return v - 1

def net(r, bp, ppy):  # net de fi-core.js: multiplicación
    k = (1 - bp / 1e4) ** (1 / ppy)
    return [(1 + x) * k - 1 for x in r]

def main():
    CASE = {"6% parejo cada mes": [1.06 ** (1 / 12) - 1] * 12,
            "+5%, −4% alternados": [.05, -.04] * 6}
    for name, r in CASE.items():
        g, f = cum(r), .00485
        each = cum([x - f / 12 for x in r])
        print(f"{name}: antes de comisión {g:.4%}, tras 48.5bp")
        print(f"  multiplicando {cum(net(r, 48.5, 12)):.4%},"
              f" resta mensual {each:.4%},"
              f" resta a fin de año {g - f:.4%}")
    PART = dict(gestion=26.5, OCIO=8, custodia=2, admin=4,
                transacciones=6, otros=2)
    print("Suma de las partes de la comisión",
          sum(PART.values()), "bp")
    print("Comisión, 1 año −2.58%, 1 año +6%,"
          " parte perdida en 10 años")
    for bp in (0, 24, 48.5):
        k = 1 - bp / 1e4
        print(f"  {bp:4.1f}bp {.9742 * k - 1:+.2%}"
              f" {1.06 * k - 1:+.2%} {1 - k ** 10:.2%}")

if __name__ == "__main__":
    main()
