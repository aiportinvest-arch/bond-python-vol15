# ch15_mbs_synth.py — Reescribe en Python cash y pv de A22 (MBS) y
# apaga los factores uno a uno para ver de dónde sale la convexidad.
# Las entradas son supuestos ilustrativos.
import math

def bond(c, y, t, f=2):       # precio del bono del cap. 2 (semestral)
    n = t * f
    return (sum(100 * c / f / (1 + y / f) ** k
                for k in range(1, n + 1)) + 100 / (1 + y / f) ** n)

def cpr_of(y, amp=0.35, base=0.06, cpn=0.06):
    s = 1 + math.exp(60 * (y - (cpn - 0.01)))
    return min(0.95, base + amp / s)

def cash(y, amp=0.35, cdr=0.0, cpn=0.06, n=360):   # A22.js:18-22
    smm = 1 - (1 - cpr_of(y, amp)) ** (1 / 12)
    dm, r, b, out = 1 - (1 - cdr) ** (1 / 12), cpn / 12, 100.0, []
    for k in range(1, n + 1):
        sched = b * r / (1 - (1 + r) ** -(n - k + 1)) - b * r
        dft = (b - sched) * dm
        prep = (b - sched - dft) * smm
        out.append((k, b * r, sched + prep + dft * 0.6))
        b -= sched + prep + dft
        if b <= 1e-9:
            break
    return out

def pv_of(cf, y):
    return sum((i + p) / (1 + y / 12) ** k for k, i, p in cf)

def wal(y):
    cf = cash(y)
    return sum(k / 12 * p for k, _, p in cf) / sum(c[2] for c in cf)

def risk(y, amp=0.35, d=0.005, fixed=None):   # revalúa a ±50 pb
    f = lambda z: pv_of(fixed or cash(z, amp), z)
    p, a, b = f(y), f(y - d), f(y + d)
    return p, (a - b) / (2 * p * d), (a + b - 2 * p) / (p * d * d)

if __name__ == "__main__":
    p0, dur, cx = risk(0.06)
    print(f"[1] CPR efectivo {cpr_of(0.06):.2%}"
          f"  WAL {wal(0.06):.2f} años"
          f"  Precio {p0:.3f}\n    Duración efectiva {dur:.2f}"
          f"  Convexidad efectiva {cx:.1f}")
    # P. MBS: cambio de precio; 1a: rendimiento a 1 año
    print("[2]  Δtasa CPR ef.    WAL  P. MBS   MBS 1a  Bono 1a")
    for dy in (-200, -100, 0, 100, 200):
        y = 0.06 + dy / 1e4
        m = pv_of(cash(y), y) / p0 - 1
        q = bond(0.06, y, 30) / bond(0.06, 0.06, 30) - 1
        print(f"    {dy:+4d}pb  {cpr_of(y):6.2%}  {wal(y):5.2f}"
              f"  {m:+6.2%}  {m + 0.06:+7.2%}  {q + 0.06:+7.2%}")
    print("[3] Aceleración / CPR efectivo / duración efectiva"
          " / convexidad efectiva")
    for amp in (0, 0.10, 0.35):
        _, d, c = risk(0.06, amp)
        print(f"    {amp:4.0%}  {cpr_of(0.06, amp):6.2%}"
              f"  {d:5.2f}  {c:+7.1f}")
    c = risk(0.06, fixed=cash(0.06))[2]
    print(f"    Convexidad con flujos fijados en 18.40%: {c:+.1f}")
    print("[4] Convexidad según la tasa de mercado:", "  ".join(
        f"{y:.0%} {risk(y)[2]:+.0f}"
        for y in (0.03, 0.05, 0.06, 0.07, 0.08)))
