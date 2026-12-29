"""Ch. 38: set the screen's lateness verdict beside the batch's."""
import ast, json, os, sys
from datetime import date, datetime, timedelta, timezone
from pathlib import Path
R = os.environ.get("AIPORT_ROOT")
if not R:
    print("AIPORT_ROOT is not set. Read ch38/out/ instead.")
    sys.exit(2)
# Do not run the batch; pull out only its lag_bd function
src = (Path(R) / "batch/fi_refresh.py").read_text("utf-8")
fn = [n for n in ast.parse(src).body
      if getattr(n, "name", "") == "lag_bd"]
exec(compile(ast.Module(fn, []), "lag_bd", "exec"))
st = json.loads((Path(R) / "site/data/fi_status.json")
                .read_text("utf-8"))
S = list(st["sources"].values())
print("Status file", st["written_utc"], "| sources", len(S),
      "| fetched OK", sum(s["ok"] for s in S))
print("Check date | late (screen) | late (batch, +5 days)")
for d in ("2026-11-30", "2026-12-01", "2026-12-02",
          "2026-12-04", "2026-12-10", "2026-12-22"):
    x = [lag_bd(s["data_as_of"], date.fromisoformat(d))
         - s["allow_bd"] for s in S]
    print(f"{d} | {sum(v > 0 for v in x):>2}"
          f" | {sum(v > 5 for v in x):>2}")
