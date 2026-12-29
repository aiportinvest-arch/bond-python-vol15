# Cómo se forma el equilibrio de mercado; precio y techo en A07
from ch07_host import load, screen
R, B = (dict(load("fi_tips")[k]) for k in ("DFII10", "T10YIE"))
nom = {r[0]: r[9] for r in load("fi_curves")["rows"]}
days = sorted(set(R) & set(B) & set(nom))
same = sum(round(nom[d] - R[d] - B[d], 2) == 0 for d in days)
print("Tesoro 10 años - real 10 años = equilibrio: "
      f"{same}/{len(days)} días")
d = days[-1]
m = ((1 + nom[d] / 100) / (1 + R[d] / 100) - 1) * 100
print(d, f"Tesoro {nom[d]} real {R[d]} equilibrio {B[d]}",
      f"por cociente {m:.2f}")
print("Rango del equilibrio", min(B.values()), max(B.values()),
      "último", list(B.items())[-1])

def frn(dm, slope=0.0, cap=9.9, shock=0.0, idx=0.03, mg=0.01):
    p = 0.0                        # 2 años, 4 pagos por año
    for k in range(8):
        r = min(idx + shock + slope * k / 4, cap)
        cf = (r + mg) * 25 + (100 if k == 7 else 0)
        p += cf / (1 + (idx + shock + dm) / 4) ** (k + 1)
    return p

print("Caso: precio en pantalla, valor del techo | precio en Python")
for name, o, k in [
        ("Valores iniciales", {}, {}),
        ("Margen de descuento 1.5%", {"dm": 1.5}, {"dm": 0.015}),
        ("Trayectoria +100 pb", {"slope": 100}, {"slope": 0.01}),
        ("+techo 3.5%", {"slope": 100, "cap": 3.5},
         {"slope": 0.01, "cap": 0.035}),
        ("+volatilidad 50%", {"slope": 100, "cap": 3.5, "vol": 50},
         {"slope": 0.01, "cap": 0.035})]:
    s = screen("A07", **o)[0]
    py = frn(**{"dm": 0.01, **k})
    print(f"{name}: {s['price']}, {s['capv']} | {py:.3f}")
print("Precio tras un choque de tasas de +200 pb "
      f"{frn(0.01, shock=0.02):.3f}")
