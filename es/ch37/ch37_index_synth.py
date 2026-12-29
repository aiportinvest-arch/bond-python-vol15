"""Cap. 37: rehace el índice sintético de la pantalla de réplica.
Los 200 bonos y 250 días son datos ficticios, todos aleatorios."""
import math, statistics as st

def rng(seed):
    """rng del motor: uniforme u (mulberry32) y normal g."""
    M = 0xFFFFFFFF; a = seed; spare = []
    def u():
        nonlocal a
        a = t = (a + 0x6D2B79F5) & M
        t = ((t ^ (t >> 15)) * (t | 1)) & M
        t ^= (t + (((t ^ (t >> 7)) * (t | 61)) & M)) & M
        return ((t ^ (t >> 14)) & M) / 2**32
    def g():
        if spare: return spare.pop()
        r = 0
        while not 0 < r < 1:
            x, y = 2 * u() - 1, 2 * u() - 1
            r = x * x + y * y
        f = math.sqrt(-2 * math.log(r) / r)
        spare.append(y * f); return x * f
    return u, g

NN, T = 200, 250
def world(fac):       # orden: factor de estrato→mercado→individual
    g = rng(4)[1]
    F = [[fac / 1e4 * g() for _ in range(8)]
         for _ in range(T)]
    mk = [0.003 * g() for _ in range(T)]
    return [[mk[t] + F[t][j % 4 * 2 + j // 4 % 2] + .005 * g()
             for j in range(NN)] for t in range(T)]

KEY = {"plazo": lambda j: j % 4, "sector": lambda j: j // 4 % 2,
       "plazo×sector": lambda j: j % 4 * 2 + j // 4 % 2}
def pick(k, how, seed=9):
    if how == "azar":          # baraja y toma los primeros k
        u = rng(seed)[0]; a = list(range(NN))
        for i in range(NN - 1, 0, -1):
            j = int(u() * (i + 1)); a[i], a[j] = a[j], a[i]
        return a[:k]
    seen = {}; order = []       # ordena por turno dentro del estrato
    for j in range(NN):
        q = KEY[how](j); seen[q] = seen.get(q, 0) + 1
        order.append((seen[q], q, j))
    return [j for *_, j in sorted(order)[:k]]

def te(R, ids):
    d = [sum(r[j] for j in ids) / len(ids) - sum(r) / NN
         for r in R]
    return st.stdev(d) * math.sqrt(252) * 100

R = world(80); ks = (5, 10, 20, 40, 80, 120, 200)
print("N.º de bonos", *ks)
for h in (*KEY, "azar"):
    print(h, *(f"{te(R, pick(k, h)):.2f}" for k in ks))
rnd = lambda R, s: te(R, pick(40, "azar", s))
v = sorted(rnd(R, s) for s in range(1, 201))
print(f"40 bonos al azar, 200 semillas: mediana"
      f" {st.median(v):.2f}, 5~95% {v[9]:.2f}~{v[189]:.2f}")
print("Casos por debajo de estratificar por plazo:",
      sum(x < te(R, pick(40, "plazo")) for x in v))
print("Al cambiar el factor de estrato"
      " (plazo / semilla 9 / mediana de 40 semillas)")
for fac in (0, 40, 100):
    X = world(fac)
    m = st.median(rnd(X, s) for s in range(1, 41))
    print(f"  {fac}bp {te(X, pick(40, 'plazo')):.2f}"
          f" / {rnd(X, 9):.2f} / {m:.2f}")
