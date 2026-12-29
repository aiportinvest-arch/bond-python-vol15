# Ejecuta cuatro pantallas; cuenta la muestra de diferenciales y emisiones
from ch08_host import load, screen
for sid, name, o in [
        ("A08", "valores iniciales", {}),
        ("A08", "diferimiento de intereses 50%", {"pd": 50}),
        ("A09", "valores iniciales", {}),
        ("A15", "valores iniciales", {}),
        ("A15", "CET1 11%", {"tg": "cet1"}),
        ("A15", "CET1 7%", {"tg": "cet1", "cet": 7}),
        ("A16", "valores iniciales", {})]:
    k = screen(sid, **o)[0]
    print(sid, name + ":", *(f"{a}={b}" for a, b in k.items()))
print("A16 resultado excedente según tasa de riesgo real:",
      "sénior | subordinado | híbrido | CoCo")
for row in screen("A16")[1]:
    print("  ", " | ".join(row))

s = load("fi_spread_kr")["series"]
k3 = dict(s["ktb3"])
x = [(v - k3[d]) * 100 for d, v in s["bbb"] if v and k3.get(d)]
ch = [x[i] - x[i - 60] for i in range(60, len(x))]
print(f"Diferencial BBB-, {len(x)} días: {min(x):.0f}~{max(x):.0f} bp,",
      f"ampliación máxima a 60 días {max(ch):.0f} bp,",
      f"ventanas con ampliación {sum(c > 0 for c in ch) / len(ch):.0%}")
mm = load("fi_market_map")
# Claves coreanas de los datos: "híbrido" y "condicional" (CoCo)
HYB, COCO = "\uc2e0\uc885", "\uc870\uac74\ubd80"
print("Con 'híbrido' en el nombre:", mm["names"][HYB],
      "con 'condicional':", mm["names"][COCO])
