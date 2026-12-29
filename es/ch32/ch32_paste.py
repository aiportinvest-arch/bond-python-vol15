# Prueba la función de lectura (parse) de Q02 con líneas de
# distintos formatos.
# La pantalla se ejecuta con ch21_screen_host.py del capítulo 21.
import json, os, re, subprocess, sys
from pathlib import Path
HERE = Path(__file__).resolve().parent
sys.path[:0] = [str(HERE), str(HERE.parent / "ch21")]
from ch21_screen_host import root, screen

rt = root("ch32_paste")
JS = """const src = require("fs").readFileSync(
  process.argv[1] + "/site/assets/screens/Q02.js", "utf8");
const UI = { mount() {}, Sel() {}, R() {} };
const parse = new Function("FIUI", src + ";return parse")(UI);
console.log(JSON.stringify(JSON.parse(process.argv[2]).map(parse)));"""

def parse(texts):  # llama tal cual al parse del archivo de pantalla
    r = subprocess.run([os.environ.get("NODE", "node"), "-e", JS,
                        rt.as_posix(), json.dumps(texts)],
                       capture_output=True, encoding="utf-8", check=True)
    return json.loads(r.stdout)

for tag, over in (("Valores iniciales", {}),
                  ("Call ejercido", {"call": "ex"})):
    k = " / ".join(map(str, screen(rt, "Q02", **over)["kpis"][:4]))
    print(f"[{tag}]",
          re.sub(r"\d+\.\d+", lambda m: f"{float(m[0]):.2f}", k))

CASES = [("Comas", "A, 4, 3, 4, 1000"),
         ("Tabulador y %", "A\t4%\t3\t4%\t1000"),
         ("Termina en 3,000", "A, 4, 3, 4, 3,000"),
         ("Campos tras 3,000", "A, 4, 3, 4, 3,000, 100, N, 0"),
         ("Comillas", 'A, 4, 3, 4, "3,000"'),
         ("Coma en el nombre", "A, B, 4, 3, 4, 1000"),
         ("Falta el nominal", "A, 4, 3, 4"),
         ("Plazo de 61 años", "A, 4, 61, 4, 1000"),
         ("Call a 5 años", "A, 4, 10, 4, 1000, 100, N, 5")]
for (name, _), h in zip(CASES, parse([c[1] for c in CASES])):
    r = h["rows"][0] if h["rows"] else None
    print(f"  {name:18}",
          f"nominal {r['face']}, compra {r['buy']}, call {r['call']}"
          if r else "cuenta como línea no leída")
h, = parse(["\n".join([CASES[0][1]] * 62)])
print(f"62 líneas: leídas {len(h['rows'])},"
      f" líneas con error {[e['n'] for e in h['errs']]}")
