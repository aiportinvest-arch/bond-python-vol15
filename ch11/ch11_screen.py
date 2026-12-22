# ch11_screen.py — 화면 파일(A13.js 등)을 브라우저 없이 node 로 돌린다.
# 12~15장의 스크립트도 이 파일의 screen() 을 불러 쓴다.
import json, os, subprocess, sys
from pathlib import Path

HOST = r"""
const fs=require("fs"), [ROOT,id,inp]=process.argv.slice(1);
const A=ROOT+"/site/assets/", rd=f=>fs.readFileSync(f,"utf8");
const FI=require(A+"fi-engine.js"), FIC=require(A+"fi-core.js");
const n=(x,d=2)=>x==null||!isFinite(x)?"—":new Intl.NumberFormat(
 "ko-KR",{minimumFractionDigits:d,maximumFractionDigits:d})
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
const t=k=>S.t.ko?S.t.ko[k]:S.t[k][0];
const r=S.render(v,{F,charts,ds,LANG:"ko",t});
console.log(JSON.stringify({kpis:r.kpis.map(k=>k.slice(0,2)),
 tables,so:r.so.map(x=>x.replace(/<[^>]+>/g,""))}));
"""

def root(out):               # 사이트 소스 폴더
    if "AIPORT_ROOT" not in os.environ:
        print(f"사이트 소스가 없으면 {out} 의"
              " 출력 파일을 읽으면 된다.")
        sys.exit(2)
    return Path(os.environ["AIPORT_ROOT"])

def screen(site, sid, **inp):  # 입력값만 바꿔 한 번 그린 결과
    r = subprocess.run(
        [os.environ.get("NODE", "node"), "-e", HOST,
         site.as_posix(), sid, json.dumps(inp)],
        capture_output=True, encoding="utf-8", check=True)
    return json.loads(r.stdout)

if __name__ == "__main__":
    ROOT = root("ch11/out/ch11_screen.txt")
    base = screen(ROOT, "A13")
    print("[1] A13 처음 값:",
          " / ".join(x for _, x in base["kpis"]))
    print("[2] 05 칸: 주가 / 선택 / 회수액 / IRR / 배수")
    for row in base["tables"][1]:
        print("   ", " / ".join(row))
    print("[3] 입력 바꾸기: 선택 / IRR / 경계 / 배수")
    for name, inp in {
            "상환권 끔": dict(red=False),
            "상환 7년": dict(T=7), "할인율 15%": dict(dr=15),
            "주가 13": dict(S=13), "배당 5%": dict(dv=5),
            "주가 40·비율 20·1년": dict(S=40, cr=20, T=1)
            }.items():
        k = [x for _, x in screen(ROOT, "A13", **inp)["kpis"]]
        print(f"    {name}: " + " / ".join(k[2:]))
