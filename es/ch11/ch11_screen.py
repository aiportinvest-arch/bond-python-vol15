# ch11_screen.py — ejecuta un archivo de pantalla (A13.js, etc.) con
# node, sin navegador. Los scripts de los capítulos 12 a 15 también
# usan la función screen() de este archivo.
import json, os, subprocess, sys
from pathlib import Path

HOST = r"""
const fs=require("fs"), [ROOT,id,inp]=process.argv.slice(1);
const A=ROOT+"/site/assets/", rd=f=>fs.readFileSync(f,"utf8");
const FI=require(A+"fi-engine.js"), FIC=require(A+"fi-core.js");
const n=(x,d=2)=>x==null||!isFinite(x)?"—":new Intl.NumberFormat(
 "en-US",{minimumFractionDigits:d,maximumFractionDigits:d})
 .format(Math.abs(x)<0.5*10**-d?0:x);
const pct=(x,d=2)=>n(x*100,d)+"%", F={n,pct,compact:String,
 spct:(x,d=2)=>(x>0?"+":"")+pct(x,d)};
const R=(id,l,a,b,s,value)=>({id,value});
const Chk=(id,l,value)=>({id,value});
let S; const FIUI={R,Chk,mount:s=>{S=s}}, v={}, ds={}, tables=[];
require("vm").runInNewContext(rd(A+"screens/"+id+".js"),
 {FI,FIC,FIUI});
S.inputs.forEach(i=>v[i.id]=i.value);
Object.assign(v,JSON.parse(inp));
for(const k of S.data||[])
 ds[k]=JSON.parse(rd(ROOT+"/site/data/"+k+".json"));
const no=()=>"", charts={line:no,bars:no,cols:no,
 table:(h,r)=>{tables.push(r);return ""}};
const t=k=>S.t.es?S.t.es[k]:S.t[k][2];
const r=S.render(v,{F,charts,ds,LANG:"es",t});
console.log(JSON.stringify({kpis:r.kpis.map(k=>k.slice(0,2)),
 tables,so:r.so.map(x=>x.replace(/<[^>]+>/g,""))}));
"""

def root(out):               # carpeta del código fuente del sitio
    if "AIPORT_ROOT" not in os.environ:
        print("Si no tiene el código fuente del sitio, basta con"
              f" leer el archivo de salida {out}.")
        sys.exit(2)
    return Path(os.environ["AIPORT_ROOT"])

def screen(site, sid, **inp):  # un render con las entradas cambiadas
    r = subprocess.run(
        [os.environ.get("NODE", "node"), "-e", HOST,
         site.as_posix(), sid, json.dumps(inp)],
        capture_output=True, encoding="utf-8", check=True)
    return json.loads(r.stdout)

if __name__ == "__main__":
    ROOT = root("ch11/out/ch11_screen.txt")
    base = screen(ROOT, "A13")
    print("[1] A13, valores iniciales:",
          " / ".join(x for _, x in base["kpis"]))
    print("[2] Panel 05: acción / elección / cobro / TIR / múltiplo")
    for row in base["tables"][1]:
        print("   ", " / ".join(row))
    print("[3] Cambio de entradas:"
          " elección / TIR / frontera / múltiplo")
    for name, inp in {
            "Sin derecho de rescate": dict(red=False),
            "Rescate a 7 años": dict(T=7),
            "Tasa de descuento 15%": dict(dr=15),
            "Acción 13": dict(S=13), "Dividendo 5%": dict(dv=5),
            "Acción 40, razón 20, 1 año": dict(S=40, cr=20, T=1)
            }.items():
        k = [x for _, x in screen(ROOT, "A13", **inp)["kpis"]]
        print(f"    {name}: " + " / ".join(k[2:]))
