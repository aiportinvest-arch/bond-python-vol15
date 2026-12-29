# ch19_fx_cap.py - Con tasas reales calcula la ganancia de la cobertura
# cambiaria (A30) y, con el motor real, el cap y el floor (A37).
# Datos: Tesoro de EE. UU., KRX y derivados de ECOS (Banco de Corea)
import os, sys, json, subprocess
from pathlib import Path

if "AIPORT_ROOT" not in os.environ:
    print("Sin el código del sitio, lea los archivos de salida"
          " en ch19/out/.")
    sys.exit(2)
ROOT = Path(os.environ["AIPORT_ROOT"]).resolve()
def load(n):
    f = ROOT / "site/data" / f"fi_{n}.json"
    return json.loads(f.read_text(encoding="utf-8"))["data"]

ust, kts = load("curves")["rows"], load("krx")["kts"]
u, k = ust[-1][9], kts[max(kts)]["10"]
print(f"EE. UU. 10 años {u}% ({ust[-1][0]}), "
      f"KTB 10 años {k}% ({max(kts)[4:6]}-{max(kts)[6:]})")
print("   Base  Cob. 1 año  UST c/cob.      vs. KTB")
for b in (-100, -40, 0):                  # KRW 2.80%, USD 3.95%
    h = ((1 + 0.028 + b / 1e4) / 1.0395 - 1) * 100
    print(f"{b:>5}bp     {h:>+6.2f}%     {u+h:>5.2f}%"
          f"     {(u+h-k)*100:>+6.1f}bp")
gap = [(kts[d]["10"] - q[9]) * 100 for q in ust
       if (d := q[0].replace("-", "")) in kts
       and kts[d].get("10") is not None and q[9] is not None]
print(f"KTB - EE. UU.: {min(gap):+.0f} a {max(gap):+.0f}bp, "
      f"{len(gap)} días de negociación")

JS = """
const FI = require(process.argv[1]), F = .03, K = .035;
let cap = 0, flo = 0, an = 0, nor = 0;
for (let i = 1; i < 8; i++) { // 2 años, trimestral; sin el 1.er trim.
  const t = i / 4, a = Math.exp(-F * (t + .25)) / 4; an += a;
  cap += FI.blk(F, K, .25, t, a); flo += FI.blk(F, K, .25, t, a, false);
  nor += FI.bach(F, K, .008, t, a);
}
console.log(JSON.stringify([cap * 100, flo * 100, an, nor * 100,
  FI.irsPvTau(.045, .04), FI.asw(100) * 1e4]));
"""
eng = (ROOT / "site/assets/fi-engine.js").as_posix()
p = subprocess.run([os.environ.get("NODE", "node"), "-e", JS, eng],
                   capture_output=True, encoding="utf-8", check=True)
cap, flo, an, nor, irs, asw = json.loads(p.stdout)
print(f"\nMotor: swap {irs:.4f}, "
      f"asset swap a precio 100: {asw:.1f}bp")
print(f"Cap {cap:.4f} - floor {flo:.4f} = {cap-flo:.4f}")
print(f"Anualidad {an:.4f} x (F-K) = {an*-0.5:.4f}, "
      f"cap con modelo normal {nor:.4f}")
cd = load("spread_kr")["series"]["cd"][-1][1]
# Préstamo de 10,000 millones de KRW; ahorro en decenas de miles de KRW
for x in (cd, cd + 1, cd + 2):
    w = min(x, 3.5) + cap / 2
    print(f"CD {x:.2f}% -> con cap {w:.2f}%, "
          f"ahorro {(x-w)*1e4:+,.0f} decenas de miles de KRW")
