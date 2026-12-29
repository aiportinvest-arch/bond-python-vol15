# Ch. 3: repayment type (A02), STRIPS (A01), guarantee multiple (A03)
def flows(equal, c=.04, T=5, f=4):  # (period, interest, principal)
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
def pieces(T, c=.04):  # coupon strips + principal strip
    ts = range(1, 2 * T + 1)
    return [(k / 2, 50 * c) for k in ts] + [(T, 100)]
def agency(sp, mult, base=3.5, T=7):  # discount at spread x multiple
    return pv(pieces(T), (base + sp * mult / 100) / 100)

if __name__ == "__main__":
    print("         Price     WAL   1bp chg Interest   +30bp")
    for eq, nm in ((False, "Bullet"), (True, "Equal ")):
        fl = flows(eq)
        wal = sum(k * p for k, _, p in fl) / 400
        dv = (price(eq, .0399) - price(eq, .0401)) / 2
        it, P, Q = sum(x[1] for x in fl), price(eq, .04), price(eq, .043)
        print(nm, f"{P:.3f}{wal:>8.3f}{dv:>10.4f}{it:>9.2f}{Q - P:>+8.2f}")
    print("\nSTRIPS Price    Dur. Yld +100bp")
    s = pieces(10)
    for nm, ps in (("Bond", s), ("Coupons", s[:20]),
                   ("Principal", s[20:]), ("First coupon", s[:1])):
        p = pv(ps, .04); q = pv(ps, .05) / p - 1
        d = (pv(ps, .0399) - pv(ps, .0401)) / p / 2e-4
        print(f"{p:>12.3f}{d:>8.2f}{q:>+11.2%}  {nm}")
    print("\nAgency spread Price In +50bp")
    for nm, m in (("Policy bank", .8), ("Public corp.", 1),
                  ("Public corp. guarantee", .6),
                  ("Fund/public agency", 1.2)):
        p = agency(50, m); q = agency(100, m) / p - 1
        print(f"{50 * m:>8.0f}bp{p:>9.3f}{q:>+9.2%}  {nm}")
