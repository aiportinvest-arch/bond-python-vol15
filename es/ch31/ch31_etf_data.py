# Módulo que reúne los cálculos preparatorios que se repiten en las
# pantallas P03, P04, Q09 y P05.
# También lo importan los scripts de los capítulos 32 a 35.
import datetime as dt, json, os, sys
from pathlib import Path
from statistics import mean

def root(out):
    if "AIPORT_ROOT" not in os.environ:
        print(f"Si no tienes el código del sitio, basta leer {out}.")
        sys.exit(2)
    return Path(os.environ["AIPORT_ROOT"])

def load(rt, name):
    p = rt / "site" / "data" / f"{name}.json"
    return json.loads(p.read_text(encoding="utf-8"))["data"]

def cross(a, b):  # suma de productos de desviaciones
    p, q = mean(a), mean(b)
    return sum((x - p) * (y - q) for x, y in zip(a, b))

def eff_dur(rets, dy):  # ols y effDur
    n, sxx, sxy = len(dy), cross(dy, dy), cross(dy, rets)
    sse = cross(rets, rets) - sxy ** 2 / sxx
    return -sxy / sxx, (sse / (n - 2) / sxx) ** .5, n

class Etf:
    def __init__(self, rt):
        self.us = load(rt, "fi_etf_stats")
        self.kr = load(rt, "fi_krx_etf")["px"]
        kts = load(rt, "fi_krx")["kts"]
        self.y3 = {d: k["3"] for d, k in kts.items()
                   if k.get("3") is not None}
        cu = load(rt, "fi_curves")["long"]
        k = 1 + cu["tenors"].index("10Y")
        self.y10 = {r[0][:7]: r[k] for r in cu["rows"]
                    if r[k] is not None}

    def is_kr(self, c): return c not in self.us

    def rows(self, c):  # [fecha, cierre, NAV]
        q = [[d] + (self.kr[d].get(c) or [None])[:2]
             for d in sorted(self.kr)]
        return [r for r in q if None not in r]

    def ex_days(self, c):  # {día de baja del NAV: fecha ex}
        r, ex = self.rows(c), {}
        for a, b, e in zip(r, r[1:], r[2:]):
            rn, rc = b[2] / a[2] - 1, e[1] / b[1] - 1
            p1, p2 = b[1] / b[2] - 1, a[1] / a[2] - 1
            if (max(rn, rc) <= -.002 and abs(rn - rc) <= .001
                    and min(p1, p1 - p2) >= .8 * abs(rn)):
                ex[b[0]] = e[0]
        return ex

    def px(self, c, restore=True):  # rendimiento en fecha ex = 0
        if not self.is_kr(c): return self.us[c]
        r, v, out = self.rows(c), 100.0, []
        ex = self.ex_days(c).values() if restore else ()
        for a, b in zip(r[:1] + r, r):
            v *= 1 if b[0] in ex else b[1] / a[1]
            out.append((f"{b[0][:4]}-{b[0][4:6]}-{b[0][6:]}", v))
        return out

    def weekly(self, px):  # {lunes: rendimiento semanal}
        m = {}
        for d, p in px:
            t = dt.date.fromisoformat(d)
            m[str(t - dt.timedelta(t.weekday()))] = p
        k = sorted(m)
        return {b: m[b] / m[a] - 1 for a, b in zip(k, k[1:])}

    def dur(self, c, skip=()):
        if self.is_kr(c):  # NAV diario vs. bono del Tesoro KR a 3 años
            y, r = self.y3, [(d, nav) for d, _, nav in self.rows(c)]
        else:  # 36 meses a fin de mes vs. Tesoro de EE. UU. a 10 años
            m = {d[:7]: p for d, p in self.us[c]}
            y, r = self.y10, sorted(m.items())[-37:]
        z = [(q / p - 1, (y[b] - y[a]) / 100)
             for (a, p), (b, q) in zip(r, r[1:])
             if a in y and b in y and b not in skip]
        return eff_dur(*zip(*z))

NAME = {"273130": "Agregado KR A", "451540": "Agregado KR B",
        "157450": "Corto plazo KR", "357870": "CD KR",
        "AGG": "AGG", "LQD": "LQD"}
W0 = dict(zip(NAME, (.25, .15, .10, .10, .25, .15)))

if __name__ == "__main__":
    E = Etf(root("ch31/out/ch31_etf_data.txt"))
    A, B, S, CD = list(NAME)[:4]
    print("Antes → después del ajuste: rend. 1 año / duración")
    for c in (A, B, S, CD):
        ex = E.ex_days(c); d, e = E.dur(c), E.dur(c, ex)
        r = [E.px(c, k)[-1][1] / 100 - 1 for k in (False, True)]
        print(f"{NAME[c]} {r[0]:+.2%} → {r[1]:+.2%} / {d[0]:.2f}"
              f"±{d[1]:.2f} → {e[0]:.2f}±{e[1]:.2f}", *ex.values())
    print("Correlación semanal: antes → después del ajuste")
    for a, b in ((A, B), (S, CD), (B, S)):
        v = []
        for k in (False, True):
            x, y = (E.weekly(E.px(c, k)) for c in (a, b))
            x, y = zip(*[(x[w], y[w]) for w in x if w in y])
            s = (cross(x, x) * cross(y, y)) ** .5
            v.append(cross(x, y) / s)
        print(f"{NAME[a]} · {NAME[b]} {v[0]:.2f} → {v[1]:.2f}")
