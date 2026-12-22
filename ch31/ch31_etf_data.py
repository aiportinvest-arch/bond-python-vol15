# P03·P04·Q09·P05 화면이 되풀이하는 준비 식을 모은 모듈
# 32~35장 스크립트도 불러 쓴다.
import datetime as dt, json, os, sys
from pathlib import Path
from statistics import mean

def root(out):
    if "AIPORT_ROOT" not in os.environ:
        print(f"사이트 소스가 없으면 {out} 를 읽으면 된다.")
        sys.exit(2)
    return Path(os.environ["AIPORT_ROOT"])

def load(rt, name):
    p = rt / "site" / "data" / f"{name}.json"
    return json.loads(p.read_text(encoding="utf-8"))["data"]

def cross(a, b):  # 편차 곱의 합
    p, q = mean(a), mean(b)
    return sum((x - p) * (y - q) for x, y in zip(a, b))

def eff_dur(rets, dy):  # ols·effDur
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

    def rows(self, c):  # [날짜, 종가, NAV]
        q = [[d] + (self.kr[d].get(c) or [None])[:2]
             for d in sorted(self.kr)]
        return [r for r in q if None not in r]

    def ex_days(self, c):  # {NAV 하락일: 분배락일}
        r, ex = self.rows(c), {}
        for a, b, e in zip(r, r[1:], r[2:]):
            rn, rc = b[2] / a[2] - 1, e[1] / b[1] - 1
            p1, p2 = b[1] / b[2] - 1, a[1] / a[2] - 1
            if (max(rn, rc) <= -.002 and abs(rn - rc) <= .001
                    and min(p1, p1 - p2) >= .8 * abs(rn)):
                ex[b[0]] = e[0]
        return ex

    def px(self, c, restore=True):  # 분배락일 수익률 = 0
        if not self.is_kr(c): return self.us[c]
        r, v, out = self.rows(c), 100.0, []
        ex = self.ex_days(c).values() if restore else ()
        for a, b in zip(r[:1] + r, r):
            v *= 1 if b[0] in ex else b[1] / a[1]
            out.append((f"{b[0][:4]}-{b[0][4:6]}-{b[0][6:]}", v))
        return out

    def weekly(self, px):  # {월요일: 주간 수익률}
        m = {}
        for d, p in px:
            t = dt.date.fromisoformat(d)
            m[str(t - dt.timedelta(t.weekday()))] = p
        k = sorted(m)
        return {b: m[b] / m[a] - 1 for a, b in zip(k, k[1:])}

    def dur(self, c, skip=()):
        if self.is_kr(c):  # NAV 일간 대 국고 3년
            y, r = self.y3, [(d, nav) for d, _, nav in self.rows(c)]
        else:  # 월말 36개월 대 미국 10년
            m = {d[:7]: p for d, p in self.us[c]}
            y, r = self.y10, sorted(m.items())[-37:]
        z = [(q / p - 1, (y[b] - y[a]) / 100)
             for (a, p), (b, q) in zip(r, r[1:])
             if a in y and b in y and b not in skip]
        return eff_dur(*zip(*z))

NAME = {"273130": "국내종합A", "451540": "국내종합B",
        "157450": "국내단기", "357870": "국내CD",
        "AGG": "AGG", "LQD": "LQD"}
W0 = dict(zip(NAME, (.25, .15, .10, .10, .25, .15)))

if __name__ == "__main__":
    E = Etf(root("ch31/out/ch31_etf_data.txt"))
    A, B, S, CD = list(NAME)[:4]
    print("되돌리기 전 → 후: 1년 수익 / 듀레이션")
    for c in (A, B, S, CD):
        ex = E.ex_days(c); d, e = E.dur(c), E.dur(c, ex)
        r = [E.px(c, k)[-1][1] / 100 - 1 for k in (False, True)]
        print(f"{NAME[c]} {r[0]:+.2%} → {r[1]:+.2%} / {d[0]:.2f}"
              f"±{d[1]:.2f} → {e[0]:.2f}±{e[1]:.2f}", *ex.values())
    print("주간 상관: 되돌리기 전 → 후")
    for a, b in ((A, B), (S, CD), (B, S)):
        v = []
        for k in (False, True):
            x, y = (E.weekly(E.px(c, k)) for c in (a, b))
            x, y = zip(*[(x[w], y[w]) for w in x if w in y])
            s = (cross(x, x) * cross(y, y)) ** .5
            v.append(cross(x, y) / s)
        print(f"{NAME[a]}·{NAME[b]} {v[0]:.2f} → {v[1]:.2f}")
