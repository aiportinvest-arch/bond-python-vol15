# Reproduce el Montecarlo de 50 emisores de C02, incluidos los números
# aleatorios, y examina los cambios reales del diferencial
import json, math, sys
from pathlib import Path
from statistics import NormalDist
HERE = Path(__file__).resolve().parent
sys.path[:0] = [str(HERE), str(HERE.parent / "ch21")]
from ch21_screen_host import root, screen

ROOT, U = root("ch23_mc50"), 0xFFFFFFFF

def gauss(a):                  # rng(seed).g del motor (ver cap. 13)
    while True:
        z = []
        for _ in range(2):
            a = (a + 0x6D2B79F5) & U
            t = ((a ^ (a >> 15)) * (a | 1)) & U
            t ^= (t + (((t ^ (t >> 7)) * (t | 61)) & U)) & U
            z.append(2 * ((t ^ (t >> 14)) / 2 ** 32) - 1)
        r = z[0] ** 2 + z[1] ** 2
        if 0 < r < 1:
            f = math.sqrt(-2 * math.log(r) / r)
            yield z[0] * f
            yield z[1] * f

def mc(seed, pd=0.02, rho=0.1, n=50, ns=4000):
    g, th = gauss(seed), NormalDist().inv_cdf(pd)
    a, b, L = math.sqrt(rho), math.sqrt(1 - rho), []
    for _ in range(ns):
        f = a * next(g)
        L.append(sum(f + b * next(g) < th for _ in range(n)) * 40 / n)
    L.sort()
    return round(sum(L) / ns, 2), round(L[3960], 2), round(L[3996], 2)

print("Semilla 7: media, 99%, 99.9%", mc(7))
r = screen(ROOT, "C02")
n = r["note"]["so1"]
print("Pantalla:", round(n["el"], 2), n["l99"][3:6], n["l999"][3:6])
q = [mc(s)[2] for s in range(1, 21)]
print("Valores al 99.9% con semillas 1-20:",
      {v: q.count(v) for v in sorted(set(q))})
f = ROOT / "site" / "data" / "fi_spread_kr.json"
D = json.loads(f.read_text(encoding="utf-8"))["data"]
for lab, tb, lag in (
        ("Diario, cambio en 21 días hábiles", D["series"], 21),
        ("Fin de mes, cambio en un mes", D["long"], 1)):
    k3 = dict(tb["ktb3"])
    s = [(d, (v - k3[d]) * 100) for d, v in tb["aa"] if d in k3]
    ch = [(b[1] - a[1], b[0]) for a, b in zip(s, s[lag:])]
    w, d = max(ch)
    print(f"{lab}: desde {s[0][0][:7]}, {len(ch)} datos,"
          f" ampliación máx. {w:.1f}bp ({d})"
          f" → {-4.5 * w / 100:.2f}%")
print("Máximo del diferencial a fin de mes",
      max((round(v), d) for d, v in s))
