# Count how many of the 84 screens and the test file call each name
# exported by the engine and the shared module (read-only)
import os, re, sys
from pathlib import Path

if "AIPORT_ROOT" not in os.environ:
    print("Without the site source, read the output files in ch99/out/ "
          "(set AIPORT_ROOT to run this script)")
    sys.exit(2)
ROOT = Path(os.environ["AIPORT_ROOT"])
A = ROOT / "site" / "assets"
eng = (A / "fi-engine.js").read_text(encoding="utf-8")
core = (A / "fi-core.js").read_text(encoding="utf-8")
screens = {p.stem: p.read_text(encoding="utf-8")
           for p in sorted((A / "screens").glob("*.js"))}
test = (ROOT / "test" / "engine.test.js").read_text(encoding="utf-8")


def exported(src, var):
    # Collect both forms: `FI.name = …` assignments and
    # Object.assign(FI, {a, b, …})
    names = set(re.findall(r"\b%s\.([A-Za-z_]\w*)\s*=" % var, src))
    pat = r"Object\.assign\(\s*%s\s*,\s*\{(.*?)\}\s*\)" % var
    for blk in re.findall(pat, src, re.S):
        names |= set(re.findall(r"([A-Za-z_]\w*)\s*(?:[:,]|$)", blk))
    return names


fi, fic = exported(eng, "FI"), exported(core, "C")
print("Names exported by the engine", len(fi),
      "· by the shared module", len(fic))


def users(prefix, name):
    return [k for k, s in screens.items()
            if re.search(r"\b%s\.%s\b" % (prefix, name), s)]


rows = [(n, users("FI", n)) for n in sorted(fi)]
used = [r for r in rows if r[1]]
print("Called by screens as FI.name", len(used),
      "· not called", len(rows) - len(used))
print("Engine names not called:",
      ", ".join(n for n, u in rows if not u))
rowsc = [(n, users("FIC", n)) for n in sorted(fic)]
print("Called by screens as FIC.name", sum(1 for _, u in rowsc if u),
      "· not called", sum(1 for _, u in rowsc if not u))
print("Shared names not called:",
      ", ".join(n for n, u in rowsc if not u))
top = sorted(rows, key=lambda r: -len(r[1]))[:8]
print("Engine names called by the most screens:",
      ", ".join("%s(%d)" % (n, len(u)) for n, u in top))
intest = [n for n in sorted(fi)
          if re.search(r"\bFI\.%s\b|\b%s\(" % (n, n), test)]
print("Engine names called by the test file", len(intest))
only_test = [n for n, u in rows if not u and n in intest]
print("Names called only by the test file, not by screens",
      len(only_test), ":", ", ".join(only_test))
