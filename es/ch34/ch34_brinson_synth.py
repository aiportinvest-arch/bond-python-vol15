# Reproduce la descomposición de Brinson y la de factores de
# bonos de la pantalla D04. Los pesos y rendimientos del benchmark
# son los valores fijos de ejemplo didáctico que usa la pantalla.
WB, RB = (.4, .4, .2), (.025, .045, .09)
NM = ("Soberanos", "Corporativos", "Otros")
dot = lambda a, b: sum(x * y for x, y in zip(a, b))

def brinson(wp, rp):  # asignación, selección, interacción por grupo
    R = dot(WB, RB)
    rows = [((p - b) * (q - R), b * (r - q), (p - b) * (r - q))
            for p, b, r, q in zip(wp, WB, rp, RB)]
    return dot(wp, rp) - R, rows

def factor(ex, wp, dD=.5, dy=-20):  # torsión 15%, mariposa 5%
    sh = -dD * dy / 1e4
    f = [sh, sh * .15, sh * .05, (wp[1] - WB[1]) * .01]
    return f + [ex - sum(f)]

show = lambda v: " ".join(f"{x + 0:+.3%}" for x in v)
if __name__ == "__main__":
    wp, rp = (.5, .3, .2), (.03, .05, .08)
    ex, rows = brinson(wp, rp)
    print(f"Benchmark {dot(WB, RB):.2%},"
          f" cartera {dot(wp, rp):.2%}")
    print("Asignación, selección, interacción")
    for n, r in zip(NM, rows): print(show(r), n)
    s = [sum(c) for c in zip(*rows)]
    print(show(s), "Total")
    print(f"|asignación| {abs(s[0]):.19f}")
    print(f"|selección|  {abs(s[1]):.19f}")
    for n, r in zip(NM, rows):
        print(f"  {n:<12} selección {r[1]:+.19f}")
    print("Exceso, asignación, selección, interacción")
    for nm, w, r in (
            ("Rendimiento de Otros 9%", wp, (.03, .05, .09)),
            ("Pesos iguales al benchmark", WB, rp),
            ("Rendimientos iguales al benchmark", wp, RB)):
        e, q = brinson(w, r)
        print(show([e] + [sum(c) for c in zip(*q)]), nm)
    print("Paralelo, torsión, mariposa, crédito, residuo")
    for dD, dy in ((.5, -20), (.5, 100), (0, -20)):
        print(show(factor(ex, wp, dD, dy)),
              f"{dD} años {dy:+d} pb")
