"""Capítulo 29. Vuelve a elegir, desde los archivos de datos, la escalera
real de bonos del Tesoro coreano (D01) y calcula rendimiento, duración
y ganancia o pérdida ante choques de tasas."""
import json, math, os, sys
from pathlib import Path

if not os.environ.get("AIPORT_ROOT"):
    print("Si no tienes el código fuente del sitio, "
          "lee los archivos de salida en ch29/out/.")
    sys.exit(2)
DATA = Path(os.environ["AIPORT_ROOT"]) / "site/data"
load = lambda f: json.loads(
    (DATA / f).read_text(encoding="utf-8"))["data"]
MM, KX = load("fi_market_map.json"), load("fi_krx.json")
SK = load("fi_spread_kr.json")["series"]
day = max(KX["kts"])
PTS = [(0.25, SK["cd"][-1][1])] + [
    (int(m), KX["kts"][day][m])
    for m in ("2", "3", "5", "10", "20", "30")]


def curve(m):
    if m <= PTS[0][0]:
        return PTS[0][1]
    for (a, ya), (b, yb) in zip(PTS, PTS[1:]):
        if m <= b:
            return ya + (yb - ya) * (m - a) / (b - a)
    return PTS[-1][1]


def bond_frac(c, y, T, f):
    n = max(1, math.ceil(T * f - 1e-9))
    ts = [T - k / f for k in range(n - 1, -1, -1)
          if T - k / f > 1e-12]
    cf = [c / f + (i == len(ts) - 1) for i in range(len(ts))]
    pv = [x / (1 + y / f) ** (t * f) for x, t in zip(cf, ts)]
    md = sum(t * p for t, p in zip(ts, pv)) / sum(pv) / (1 + y / f)
    cx = (sum(p * t * (t + 1 / f) for t, p in zip(ts, pv))
          / (1 + y / f) ** 2 / sum(pv))
    return md, cx


BONDS = []
for r in MM["products"]["gov"]["rows"]:
    if r["yrs"] < 0.3 or r.get("cpn") is None or not r.get("mat"):
        continue
    c, t = curve(r["yrs"]), KX["trd"]["isin"].get(r["isin"])
    y = t[0] if t else None
    # se descartan operaciones a más de 0.6 pp de la curva
    est = y is None or y < 0.3 or abs(y - c) > 0.6
    y = c if est else y
    freq = r.get("int") or ""
    f = 4 if "3" in freq else 2 if "6" in freq else 1
    md, cx = bond_frac(r["cpn"] / 100, y / 100,
                       max(r["yrs"], 1 / f), f)
    BONDS.append(dict(r, y=y, est=est, md=md, cx=cx))


def near(t, used):
    return min((b for b in BONDS if b["isin"] not in used),
               key=lambda b: (abs(b["yrs"] - t) + 0.15 * b["est"],
                              -b["bal"]))


def report(name, legs):
    s = lambda k: sum(w * b[k] for b, w in legs)
    pl = lambda bp: (-s("md") * bp / 1e4
                     + 0.5 * s("cx") * (bp / 1e4) ** 2)
    print(f"{name:<12} rend. {s('y'):.3f}%  duración {s('md'):.2f}"
          f"  convexidad {s('cx'):.1f}"
          f"  +100 pb {pl(100):.2%}  +200 pb {pl(200):.2%}")


print(f"Fecha de la curva {day}, bonos candidatos: {len(BONDS)} "
      f"(con rendimiento negociado: "
      f"{sum(not b['est'] for b in BONDS)})")
used, lad = set(), []
for t in range(1, 6):
    b = near(t, used)
    used.add(b["isin"])
    lad.append((b, 0.2))
    print(f"  Año {t}: vence {b['mat'][:4]}-{b['mat'][4:6]}"
          f"  cupón {b['cpn']:.3f}%  rend. {b['y']:.3f}%"
          f"  duración {b['md']:.2f}")
report("Escalera", lad)
s = near(1, set())
g = near(5, {s["isin"]})
wl = (3 - s["md"]) / (g["md"] - s["md"])
report(f"Barbell({wl:.0%})", [(s, 1 - wl), (g, wl)])
report("Bullet", [(min(
    BONDS, key=lambda b: abs(b["md"] - 3) + 0.3 * b["est"]), 1.0)])
