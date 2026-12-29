"""Capítulo 28: estado de los límites, pérdidas por choque
y límites calculados a la inversa."""
AMT = 1000   # cientos de millones de KRW, entrada de ejemplo
LOSS = {"Emisor": 0.60, "Grupo": 0.60, "BBB o menor": 0.06}

def judge(use, limit, warn=0.80):
    if use > limit:
        return "Incumplimiento"
    return "Alerta" if use >= warn * limit else "Normal"

def judge_dur(d, lo, hi):
    if d < lo or d > hi:
        return "Incumplimiento"
    band = (hi - lo) * 0.1
    return "Alerta" if d - lo < band or hi - d < band else "Normal"

def shocks(iss, grp, bbb, dur):
    out = {k: v / 100 * LOSS[k] * AMT
           for k, v in zip(LOSS, (iss, grp, bbb))}
    return {**out, "Tasas +100 pb": dur * 0.01 * AMT}

print(f"Duración 5.5 años (3-7) {judge_dur(5.5, 3, 7)}")
for name, use, lim in (("Emisor", 8.5, 10), ("Grupo", 12, 15),
                       ("BBB o menor", 10.5, 10)):
    print(f"{name} {use}/{lim}%  utilización {use / lim:.0%}"
          f"  {judge(use, lim)}")

now, full = shocks(8.5, 12, 10.5, 5.5), shocks(10, 15, 10, 7)
print("\nPérdida por choque (cientos de millones de KRW)")
print(f"{'Choque':<14} {'Actual':>7} {'Límite':>7}")
for k in now:
    print(f"{k:<14} {now[k]:7.1f} {full[k]:7.1f}")
s = sum(now.values())
print(f"Suma simple {s:.1f} ({s / AMT:.1%}), "
      f"todo en el límite {sum(full.values()):.1f}")
print("Si el mayor emisor pertenece al mayor grupo: "
      f"{s - now['Emisor']:.1f}")

print("\nLímites según la pérdida tolerada")
print(f"{'Pérdida':>8}{'Emisor/grupo':>14}"
      f"{'BBB o menor':>13}{'Duración':>12}")
for tol in (0.03, 0.05, 0.10):
    print(f"{tol:>8.0%}{tol / 0.6:14.1%}"
          f"{min(1, tol / 0.06):13.1%}{tol / 0.01:7.0f} años")
