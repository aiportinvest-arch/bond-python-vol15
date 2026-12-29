"""Cap. 26: recalcula VaR, ES y crisis con precios reales de ETF."""
import json, math, os, subprocess, sys
from pathlib import Path
from statistics import mean

if not os.environ.get("AIPORT_ROOT"):
    print("Si no tiene el código fuente del sitio, "
          "lea los archivos de salida en ch26/out/.")
    sys.exit(2)
SITE = Path(os.environ["AIPORT_ROOT"]) / "site"
RAW = (SITE / "data/fi_etf_stats.json").read_text("utf-8")
D = json.loads(RAW)["data"]
JS = """const C=require(process.argv[1]+'/assets/fi-core.js');
const r=JSON.parse(require('fs').readFileSync(0,'utf8'));
const f=m=>C.varCvar(r,{alpha:0.99,h:10,method:m});
console.log(JSON.stringify([f('hist'),f('normal')]))"""

def rets(px):
    return [b[1] / a[1] - 1 for a, b in zip(px, px[1:])]

def var_es(r, h=1):
    loss = sorted(-x for x in r)
    v = loss[math.ceil(0.99 * len(loss)) - 1]
    return v * h ** 0.5, mean(x for x in loss if x >= v) * h ** 0.5

print("VaR/ES a 10 días")
print("ETF  Histórico    Sitio hist.  Sitio norm.")
for s in ("SHY", "IEF", "TLT", "LQD", "HYG"):
    r = rets(D[s])[-500:]
    v, e = var_es(r, 10)
    a, b = json.loads(subprocess.check_output(
        [os.environ.get("NODE", "node"), "-e", JS, str(SITE)],
        input=json.dumps(r).encode()))
    print(f"{s}  {v:.2%}/{e:.2%}  {a['var']:.2%}/{a['es']:.2%}"
          f"  {b['var']:.2%}/{b['es']:.2%}")

x = rets(D["IEF"])
hit = sum(-x[i] > var_es(x[i - 250:i])[0]
          for i in range(len(x) - 500, len(x)))
print(f"Backtest de IEF: {hit} días de exceso en 500 (esperados: 5)")

OUT = [("2008-09-01", "2009-03-31"), ("2020-02-15", "2020-04-30"),
       ("2022-01-01", "2022-12-31")]
print("\nVaR a 1 semana: total, sin crisis, razón, peor semana")
for s in ("IEF", "LQD", "HYG", "AGG"):
    wk = list(zip([d for d, _ in D["long"][s][1:]], rets(D["long"][s])))
    a = var_es([q for _, q in wk])[0]
    c = var_es([q for d, q in wk
                if not any(m <= d <= n for m, n in OUT)])[0]
    d, q = min(wk, key=lambda t: t[1])
    print(f"{s}  {a:.2%}  {c:.2%}  {a / c:.2f}  {q:.2%} ({d})")

MIX = {"IEF": 0.5, "LQD": 0.3, "HYG": 0.2}
print("\nCartera 50/30/20 en crisis reales: valor final, mínimo")
for a, b in OUT[:2] + [("2022-01-01", "2022-10-31")]:
    px = {s: [p for d, p in D["long"][s] if a <= d <= b]
          for s in MIX}
    v = [sum(w * px[s][i] / px[s][0] for s, w in MIX.items())
         - 1 for i in range(len(px["IEF"]))]
    print(f"  {a[:7]}~{b[:7]}  {v[-1]:+.1%}  {min(v):+.1%}")
