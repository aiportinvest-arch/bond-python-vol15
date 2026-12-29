# ch13_screen.py — runs the A18 screen file in node to check it against
# the Python results, and re-adds the Korea Securities Depository (KSD)
# outstanding balances.
import json, sys
from pathlib import Path

HERE = Path(__file__).resolve().parent
sys.path[:0] = [str(HERE), str(HERE.parent / "ch11")]
from ch11_screen import root, screen

ROOT = root("ch13/out/ch13_screen.txt")
print("[1] Input: early / touch / loss / life (y) / expected return")
for name, inp in {
        "Defaults": {}, "Volatility 40%": dict(vol=40),
        "Coupon 15%": dict(cpn=15),
        "Step-down 0": dict(sd=0), "Knock-in 70%": dict(ki=70),
        "DLS": dict(kind="dls"),
        "30,000 paths": dict(np=30000)}.items():
    k = [x for _, x in screen(ROOT, "A18", **inp)["kpis"]]
    print(f"    {name}: " + " / ".join(k))
D = json.loads((ROOT / "site" / "data" / "fi_els.json")
               .read_text(encoding="utf-8"))
it = D["data"]["items"][0]
iss = D["data"]["issuers"]
print(f"[2] KSD outstanding ({D['data_as_of']}),"
      f" {len(iss)} securities firms")
print("    Total row / sum of firms / top-5 share / no. of issues")
for k in ("els", "dls", "elb", "dlb"):
    v = sorted((i[k] for i in iss), reverse=True)
    print(f"    {k.upper()} {int(it[k + 'IssuRema']):,} /"
          f" {sum(v):,.0f} / {sum(v[:5]) / sum(v):.1%} /"
          f" {int(it[k + 'UnredSecncnt']):,}")
