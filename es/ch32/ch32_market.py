# Recalcula las cifras de Q01 (buscador de bonos) y Q03
# (calendario de vencimientos).
import sys
from collections import Counter
from pathlib import Path
HERE = Path(__file__).resolve().parent
sys.path[:0] = [str(HERE), str(HERE.parent / "ch31")]
from ch31_etf_data import load, root

rt = root("ch32/out/ch32_market.txt")
M, K = load(rt, "fi_market_map"), load(rt, "fi_krx")
kinds = {}  # ISIN → tipos en los que aparece
info, raw = {}, 0
for kind, P in M["products"].items():
    for r in P["rows"]:
        raw += r["bal"] / 1e12 * (r["ccy"] == "KRW")
        kinds.setdefault(r["isin"], []).append(kind)
        info[r["isin"]] = r
krw = [r for r in info.values() if r["ccy"] == "KRW"]
bal = sum(r["bal"] for r in krw) / 1e12
whole = sum(x["bal"] for x in M["kinds"].values()) / 1e12
trd = K["trd"]["isin"]
n = sum((trd.get(i) or [0])[0] > 0 for i in info)
print(f"{sum(map(len, kinds.values()))} filas → {len(info)} emisiones,"
      f" emisiones en varios tipos:"
      f" {sum(len(k) > 1 for k in kinds.values())}")
print(f"Saldo en KRW: {bal:,.1f} billones de KRW"
      f" (antes de unificar {raw:,.1f}),\n"
      f"  {bal / whole:.1%} del total de"
      f" {whole:,.0f} billones de KRW")
print(f"Bonos en divisas: {len(info) - len(krw)},"
      f" con rendimiento negociado: {n} emisiones")

mon = Counter()
for r in krw: mon[r["mat"][:6]] += r["bal"] / 1e12
ym = [f"{2026 + (11 + i) // 12}{(11 + i) % 12 + 1:02d}"
      for i in range(24)]
m = [mon[k] for k in ym]; top = m.index(max(m))
print(f"Vencimientos: 12 meses {sum(m[:12]):.2f} billones de KRW,"
      f" 24 meses {sum(m):.2f} billones de KRW")
print(f"Mes más cargado: {ym[top]}, {m[top]:.2f} billones de KRW;"
      f" cuatro meses mayores:"
      f" {sum(sorted(m[:12])[-4:]) / sum(m[:12]):.0%}")
