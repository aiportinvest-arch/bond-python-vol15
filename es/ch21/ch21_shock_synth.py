# Reescribe bond, curveShock y bondLoss (supuestos ilustrativos)
TS, W, Y = [2, 5, 10, 30], [0.25] * 4, 0.04
LA, DL = 0.9, 7.0       # pasivo/activo, duración del pasivo

def bond(c, y, T, f=2):
    n, P, A, X = int(T * f), 0.0, 0.0, 0.0
    for k in range(1, n + 1):
        t, cf = k / f, 100 * c / f + (100 if k == n else 0)
        d = (1 + y / f) ** k
        P, A = P + cf / d, A + t * cf / d
        X += cf * t * (t + 1 / f) / (1 + y / f) ** (k + 2)
    return P, A / P / (1 + y / f), X / P

def dy_at(T, kind, bp, pv=5, mn=0.5, mx=30):
    if kind == "parallel":
        return bp / 1e4
    if kind == "twist":
        return bp / 1e4 * (T - pv) / (mx - mn) * 2
    return bp / 1e4 * (abs(T - pv) / max(pv - mn, mx - pv) * 2 - 1)

def port(kind, bp, w=W):
    return sum(a * (bond(Y, Y + dy_at(T, kind, bp), T)[0] / 100 - 1)
               for a, T in zip(w, TS))

NAMES = {"parallel": "paralelo", "twist": "rotación",
         "butterfly": "mariposa"}
md = [bond(Y, Y, T)[1] for T in TS]
D = sum(a * m for a, m in zip(W, md))
CX = sum(a * bond(Y, Y, T)[2] for a, T in zip(W, TS))
print(f"[1] Duración {D:.3f}, convexidad {CX:.1f},"
      f" brecha {D - LA * DL:+.2f}")
print("    Aportes", ", ".join(f"{a * m:.2f}({a * m / D:.0%})"
                               for a, m in zip(W, md)))
print("[2] Choque +100: cambio (pb) a 0.5, 2, 5, 10 y 30 años"
      " y resultado")
for kind in ("parallel", "twist", "butterfly"):
    s = [dy_at(T, kind, 100) * 1e4 for T in [0.5] + TS]
    print(f"  {NAMES[kind]:9}", *(f"{x:+5.0f}" for x in s),
          f"{port(kind, 100):+8.2%}")
print("[3] Choque paralelo: exacto / aprox. orden 1 / aprox. orden 2")
for bp in (-200, -100, 100, 200):
    dy = bp / 1e4
    a1 = -D * dy
    print(f"  {bp:+4d}pb  {port('parallel', bp):+7.2%}  {a1:+7.2%}"
          f"  {a1 + CX * dy * dy / 2:+7.2%}")
k = (LA * DL - D) / (md[3] - sum(md[:3]) / 3)
w0 = [0.25 - k / 3] * 3 + [0.25 + k]
print(f"[4] Cartera con brecha 0: 2, 5 y 10 años {w0[0]:.1%} c/u,"
      f" 30 años {w0[3]:.1%}")
for kind in ("parallel", "twist"):
    a, l = port(kind, 100, w0) * 100, -LA * 100 * DL * dy_at(7, kind, 100)
    print(f"  {NAMES[kind]:9} activo {a:+.2f} - pasivo {l:+.2f}"
          f" = patrimonio {a - l:+.2f}")
