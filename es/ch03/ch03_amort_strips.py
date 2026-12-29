# Capítulo 3: amortización (A02), STRIPS (A01),
# multiplicador de garantía (A03)
def flows(equal, c=.04, T=5, f=4):  # (cuota, interés, principal)
    n, bal, out = T * f, 100.0, []
    for k in range(1, n + 1):
        p = 100 / n if equal else (100 if k == n else 0)
        out.append((k, bal * c / f, p)); bal -= p
    return out

def price(eq, y, f=4):
    return sum((i + p) / (1 + y / f) ** k
               for k, i, p in flows(eq))

def pv(ps, y):
    return sum(a / (1 + y / 2) ** (2 * t) for t, a in ps)
def pieces(T, c=.04):  # piezas de interés + pieza de principal
    ts = range(1, 2 * T + 1)
    return [(k / 2, 50 * c) for k in ts] + [(T, 100)]
def agency(sp, mult, base=3.5, T=7):  # descuenta con multiplicador
    return pv(pieces(T), (base + sp * mult / 100) / 100)

if __name__ == "__main__":
    # P.medio: vencimiento medio ponderado en años
    print("       Precio P.medio    Δ 1 pb  Interés  +30 pb")
    for eq, nm in ((False, "Único"), (True, "Igual")):
        fl = flows(eq)
        wal = sum(k * p for k, _, p in fl) / 400
        dv = (price(eq, .0399) - price(eq, .0401)) / 2
        it = sum(x[1] for x in fl)
        P, Q = price(eq, .04), price(eq, .043)
        print(nm, f"{P:.3f}{wal:>8.3f}{dv:>10.4f}{it:>9.2f}"
              f"{Q - P:>+8.2f}")
    print("\nSTRIP Precio  Durac.    +100 pb  Pieza")
    s = pieces(10)
    for nm, ps in (("Bono", s), ("Interés", s[:20]),
                   ("Principal", s[20:]),
                   ("Primer interés", s[:1])):
        p = pv(ps, .04); q = pv(ps, .05) / p - 1
        d = (pv(ps, .0399) - pv(ps, .0401)) / p / 2e-4
        print(f"{p:>12.3f}{d:>8.2f}{q:>+11.2%}  {nm}")
    print("\n  Aplicado   Precio   +50 pb  Bono de agencia")
    for nm, m in (("Banca pública de fomento", .8),
                  ("Empresa pública", 1),
                  ("Garantía de empresa pública", .6),
                  ("Fondo o entidad pública", 1.2)):
        p = agency(50, m); q = agency(100, m) / p - 1
        print(f"{50 * m:>8.0f}pb{p:>9.3f}{q:>+9.2%}  {nm}")
