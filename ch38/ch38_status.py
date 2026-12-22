"""38장: 화면의 지연 판정과 배치의 판정을 나란히 놓는다."""
import ast, json, os, sys
from datetime import date, datetime, timedelta, timezone
from pathlib import Path
R = os.environ.get("AIPORT_ROOT")
if not R:
    print("AIPORT_ROOT 가 없습니다. ch38/out/ 을 읽으세요.")
    sys.exit(2)
# 배치는 실행하지 않고 lag_bd 함수 하나만 꺼낸다
src = (Path(R) / "batch/fi_refresh.py").read_text("utf-8")
fn = [n for n in ast.parse(src).body
      if getattr(n, "name", "") == "lag_bd"]
exec(compile(ast.Module(fn, []), "lag_bd", "exec"))
st = json.loads((Path(R) / "site/data/fi_status.json")
                .read_text("utf-8"))
S = list(st["sources"].values())
print("상태 파일", st["written_utc"], "| 원천", len(S),
      "| 수집 성공", sum(s["ok"] for s in S))
print("점검일 | 화면 기준 초과 | 배치 기준 초과(+5일)")
for d in ("2026-11-30", "2026-12-01", "2026-12-02",
          "2026-12-04", "2026-12-10", "2026-12-22"):
    x = [lag_bd(s["data_as_of"], date.fromisoformat(d))
         - s["allow_bd"] for s in S]
    print(f"{d} | {sum(v > 0 for v in x):>2}"
          f" | {sum(v > 5 for v in x):>2}")
