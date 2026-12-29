"""Cap. 39: reproduce lo que hace el marco (valores de
reproducción y signos)."""
from math import floor

def play_values(lo, hi, step, default):
    """Hasta 21 puntos; el valor inicial pasa al final."""
    n = max(1, floor((hi - lo) / step + 0.5))
    k = min(n, 20)
    v = [lo + floor(j * n / k + 0.5) * step
         for j in range(k + 1)]
    return [x for x in v if x != default] + [default]
for name, a in (("A01 choque (pb)", (-200, 200, 25, 100)),
                ("A24 correlación (%)", (1, 90, 1, 15))):
    v = play_values(*a)
    print(name, f"{len(v)} escenas {len(v) / 5:.1f} s:", *v)

def signed(x, d):
    """Pone signo solo si el texto redondeado tiene algún 1-9."""
    s = f"{abs(x):.{d}f}"
    if not any(c in "123456789" for c in s): return s
    return ("+" if x > 0 else "\u2212") + s
print("Formato simple → formato del marco")
for x in (0.0149, -0.00004, -7.785):
    print(f"  {x:+.4f} → {signed(x, 4)}")
