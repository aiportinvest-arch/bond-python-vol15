"""37장: 지수 복제 화면의 합성 지수를 다시 만든다.
200종목·250일 모두 난수로 만든 가상 자료다."""
import math, statistics as st

def rng(seed):
    """엔진 rng: 균등난수 u(mulberry32)와 정규난수 g."""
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
def world(fac):                 # 순서: 층 요인→시장→개별
    g = rng(4)[1]
    F = [[fac / 1e4 * g() for _ in range(8)]
         for _ in range(T)]
    mk = [0.003 * g() for _ in range(T)]
    return [[mk[t] + F[t][j % 4 * 2 + j // 4 % 2] + .005 * g()
             for j in range(NN)] for t in range(T)]

KEY = {"만기": lambda j: j % 4, "섹터": lambda j: j // 4 % 2,
       "만기×섹터": lambda j: j % 4 * 2 + j // 4 % 2}
def pick(k, how, seed=9):
    if how == "무작위":          # 섞은 뒤 앞에서 k개
        u = rng(seed)[0]; a = list(range(NN))
        for i in range(NN - 1, 0, -1):
            j = int(u() * (i + 1)); a[i], a[j] = a[j], a[i]
        return a[:k]
    seen = {}; order = []       # 층마다 몇 번째인지로 줄 세우기
    for j in range(NN):
        q = KEY[how](j); seen[q] = seen.get(q, 0) + 1
        order.append((seen[q], q, j))
    return [j for *_, j in sorted(order)[:k]]

def te(R, ids):
    d = [sum(r[j] for j in ids) / len(ids) - sum(r) / NN
         for r in R]
    return st.stdev(d) * math.sqrt(252) * 100

R = world(80); ks = (5, 10, 20, 40, 80, 120, 200)
print("종목 수", *ks)
for h in (*KEY, "무작위"):
    print(h, *(f"{te(R, pick(k, h)):.2f}" for k in ks))
rnd = lambda R, s: te(R, pick(40, "무작위", s))
v = sorted(rnd(R, s) for s in range(1, 201))
print(f"무작위 40종목, 씨앗 200개: 중앙값"
      f" {st.median(v):.2f}, 5~95% {v[9]:.2f}~{v[189]:.2f}")
print("만기 층화보다 작은 경우",
      sum(x < te(R, pick(40, "만기")) for x in v), "번")
print("층 요인을 바꾸면(만기 / 씨앗 9 / 씨앗 40개 중앙값)")
for fac in (0, 40, 100):
    X = world(fac)
    m = st.median(rnd(X, s) for s in range(1, 41))
    print(f"  {fac}bp {te(X, pick(40, '만기')):.2f}"
          f" / {rnd(X, 9):.2f} / {m:.2f}")
