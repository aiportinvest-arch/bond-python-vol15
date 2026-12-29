# Cuenta cuántas de las 84 pantallas y el archivo de pruebas llaman a
# los nombres que exportan el motor y el módulo común (solo lectura)
import os, re, sys
from pathlib import Path

if "AIPORT_ROOT" not in os.environ:
    print("Sin el código fuente del sitio, basta con leer los archivos "
          "de salida en ch99/out/ (se ejecuta si se define AIPORT_ROOT)")
    sys.exit(2)
ROOT = Path(os.environ["AIPORT_ROOT"])
A = ROOT / "site" / "assets"
eng = (A / "fi-engine.js").read_text(encoding="utf-8")
core = (A / "fi-core.js").read_text(encoding="utf-8")
screens = {p.stem: p.read_text(encoding="utf-8")
           for p in sorted((A / "screens").glob("*.js"))}
test = (ROOT / "test" / "engine.test.js").read_text(encoding="utf-8")


def exported(src, var):
    # Reúne todas las formas: `FI.nombre =`, `FI.nombre = …` y
    # también Object.assign(FI, {a, b, …})
    names = set(re.findall(r"\b%s\.([A-Za-z_]\w*)\s*=" % var, src))
    pat = r"Object\.assign\(\s*%s\s*,\s*\{(.*?)\}\s*\)" % var
    for blk in re.findall(pat, src, re.S):
        names |= set(re.findall(r"([A-Za-z_]\w*)\s*(?:[:,]|$)", blk))
    return names


fi, fic = exported(eng, "FI"), exported(core, "C")
print("Nombres que exporta el motor", len(fi),
      "· nombres que exporta el módulo común", len(fic))


def users(prefix, name):
    return [k for k, s in screens.items()
            if re.search(r"\b%s\.%s\b" % (prefix, name), s)]


rows = [(n, users("FI", n)) for n in sorted(fi)]
used = [r for r in rows if r[1]]
print("Llamados por las pantallas como FI.nombre", len(used),
      "· no llamados", len(rows) - len(used))
print("Nombres del motor no llamados:",
      ", ".join(n for n, u in rows if not u))
rowsc = [(n, users("FIC", n)) for n in sorted(fic)]
print("Llamados por las pantallas como FIC.nombre",
      sum(1 for _, u in rowsc if u),
      "· no llamados", sum(1 for _, u in rowsc if not u))
print("Nombres comunes no llamados:",
      ", ".join(n for n, u in rowsc if not u))
top = sorted(rows, key=lambda r: -len(r[1]))[:8]
print("Nombres del motor llamados por más pantallas:",
      ", ".join("%s(%d)" % (n, len(u)) for n, u in top))
intest = [n for n in sorted(fi)
          if re.search(r"\bFI\.%s\b|\b%s\(" % (n, n), test)]
print("Nombres del motor que llama el archivo de pruebas", len(intest))
only_test = [n for n, u in rows if not u and n in intest]
print("Nombres que solo llaman las pruebas, no las pantallas",
      len(only_test), ":", ", ".join(only_test))
