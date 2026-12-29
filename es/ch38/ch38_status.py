"""Capítulo 38: pone lado a lado el criterio de retraso de la
pantalla y el del proceso por lotes."""
import ast, json, os, sys
from datetime import date, datetime, timedelta, timezone
from pathlib import Path
R = os.environ.get("AIPORT_ROOT")
if not R:
    print("Falta AIPORT_ROOT. Consulte ch38/out/.")
    sys.exit(2)
# No se ejecuta el lote; solo se extrae la función lag_bd
src = (Path(R) / "batch/fi_refresh.py").read_text("utf-8")
fn = [n for n in ast.parse(src).body
      if getattr(n, "name", "") == "lag_bd"]
exec(compile(ast.Module(fn, []), "lag_bd", "exec"))
st = json.loads((Path(R) / "site/data/fi_status.json")
                .read_text("utf-8"))
S = list(st["sources"].values())
print("Archivo de estado", st["written_utc"], "| fuentes", len(S),
      "| descargas correctas", sum(s["ok"] for s in S))
print("Revisión   | Exceso pantalla | Exceso lote (+5 días)")
for d in ("2026-11-30", "2026-12-01", "2026-12-02",
          "2026-12-04", "2026-12-10", "2026-12-22"):
    x = [lag_bd(s["data_as_of"], date.fromisoformat(d))
         - s["allow_bd"] for s in S]
    print(f"{d} | {sum(v > 0 for v in x):>15}"
          f" | {sum(v > 5 for v in x):>21}")
