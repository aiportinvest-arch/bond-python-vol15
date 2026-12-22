# 엔진·공용 모듈이 내보내는 이름을 84개 화면과 시험 파일이 얼마나 부르는지 센다(읽기 전용)
import os, re, sys
from pathlib import Path

if "AIPORT_ROOT" not in os.environ:
    print("사이트 소스가 없으면 ch99/out/ 의 출력 파일을 읽으면 된다 (AIPORT_ROOT 를 지정하면 돈다)")
    sys.exit(2)
ROOT = Path(os.environ["AIPORT_ROOT"])
A = ROOT / "site" / "assets"
eng = (A / "fi-engine.js").read_text(encoding="utf-8")
core = (A / "fi-core.js").read_text(encoding="utf-8")
screens = {p.stem: p.read_text(encoding="utf-8") for p in sorted((A / "screens").glob("*.js"))}
test = (ROOT / "test" / "engine.test.js").read_text(encoding="utf-8")


def exported(src, var):
    # `FI.이름 =` 또는 `FI.이름 = …`, 그리고 Object.assign(FI, {a, b, …}) 형태를 모두 모은다
    names = set(re.findall(r"\b%s\.([A-Za-z_]\w*)\s*=" % var, src))
    for blk in re.findall(r"Object\.assign\(\s*%s\s*,\s*\{(.*?)\}\s*\)" % var, src, re.S):
        names |= set(re.findall(r"([A-Za-z_]\w*)\s*(?:[:,]|$)", blk))
    return names


fi, fic = exported(eng, "FI"), exported(core, "C")
print("엔진 내보내는 이름", len(fi), "· 공용 모듈 내보내는 이름", len(fic))


def users(prefix, name):
    return [k for k, s in screens.items() if re.search(r"\b%s\.%s\b" % (prefix, name), s)]


rows = [(n, users("FI", n)) for n in sorted(fi)]
used = [r for r in rows if r[1]]
print("화면이 FI.이름 으로 부르는 것", len(used), "· 부르지 않는 것", len(rows) - len(used))
print("부르지 않는 엔진 이름:", ", ".join(n for n, u in rows if not u))
rowsc = [(n, users("FIC", n)) for n in sorted(fic)]
print("화면이 FIC.이름 으로 부르는 것", sum(1 for _, u in rowsc if u), "· 부르지 않는 것", sum(1 for _, u in rowsc if not u))
print("부르지 않는 공용 이름:", ", ".join(n for n, u in rowsc if not u))
top = sorted(rows, key=lambda r: -len(r[1]))[:8]
print("가장 많은 화면이 부르는 엔진 이름:", ", ".join("%s(%d)" % (n, len(u)) for n, u in top))
intest = [n for n in sorted(fi) if re.search(r"\bFI\.%s\b|\b%s\(" % (n, n), test)]
print("시험 파일이 부르는 엔진 이름", len(intest))
only_test = [n for n, u in rows if not u and n in intest]
print("화면은 안 부르고 시험만 부르는 이름", len(only_test), ":", ", ".join(only_test))
