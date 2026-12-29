# Port the screen's Jacobi rotation and recover the factors from
# synthetic curve changes whose answer is known
import math, random

MATS = [1, 2, 3, 5, 7, 10, 20, 30]

def cov_mat(rows):                      # FI.covMat: divides by n-1
    n, cols = len(rows), list(zip(*rows))
    d = [[x - sum(c) / n for x in c] for c in cols]
    return [[sum(x * y for x, y in zip(a, b)) / (n - 1) for b in d]
            for a in d]

def jacobi(C, sweeps=80, eps=1e-14):
    n, A = len(C), [r[:] for r in C]
    V = [[float(i == j) for j in range(n)] for i in range(n)]
    last = 0
    for sw in range(sweeps):
        for p in range(n):
            for q in range(p + 1, n):
                if abs(A[p][q]) < eps:
                    continue
                th = (A[q][q] - A[p][p]) / (2 * A[p][q])
                last = sw + 1
                t = math.copysign(1, th or 1) / (
                    abs(th) + math.hypot(th, 1))
                c = 1 / math.hypot(t, 1)
                s = t * c
                for M in (A, V):        # rotate columns; V accumulates
                    for r in M:
                        r[p], r[q] = (c * r[p] - s * r[q],
                                      s * r[p] + c * r[q])
                A[p], A[q] = (
                    [c * x - s * y for x, y in zip(A[p], A[q])],
                    [s * x + c * y for x, y in zip(A[p], A[q])])
    E = sorted(((A[i][i], [r[i] for r in V]) for i in range(n)),
               reverse=True)
    return E, last

# std devs of level, slope, curvature (bp) + noise
def simulate(lv, sl, cv, n=250):
    g = random.Random(1).gauss
    z = [math.log(m) / math.log(30) for m in MATS]
    f = [(g(0, lv), g(0, sl), g(0, cv)) for _ in range(n)]
    return [[a + b * (2 * x - 1) + c * (1 - 4 * abs(x - 0.5))
             + g(0, 0.3) for x in z] for a, b, c in f]

for sds in ((6, 2, 0.8), (6, 4, 0.8), (3, 4, 0.8)):
    C = cov_mat(simulate(*sds))
    E, used = jacobi(C)
    tot = sum(e for e, _ in E)
    print("Std devs", sds, "→ shares",
          " / ".join(f"{e / tot:.1%}" for e, _ in E[:3]),
          f"| {used} sweeps"
          f" | trace {sum(C[i][i] for i in range(8)):.3f}"
          f" = eigenvalue sum {tot:.3f}")
    v = E[0][1]
    print("   First factor",
          *(f"{x * math.copysign(1, sum(v)):.2f}" for x in v))
