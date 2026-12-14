import gdstk, math, re, collections, sys
import route as R
from geo import LM, load
INV={v:k for k,v in LM.items()}
L=lambda n,p="drawing": INV[(n,p)]
out=gdstk.Library(unit=1e-6,precision=1e-9); tops={}
for tag,f,top in (("pla","pla.gds","pla"),("ckb","ckbuf.gds","ckbuf"),("lat","latch8.gds","latch8"),("mux","mux3_8.gds","mux3_8"),("tdr","tdrv8.gds","tdrv8"),
                  ("sh","shifter8.gds","shifter8"),("add","adder8.gds","ps6_adder_sub_8bit"),("mem","ps8_mem.gds","ps8_mem")):
    lib=gdstk.read_gds(f)
    for c in lib.cells:
        if c.name==top: tops[top]=c
        else: c.name=tag+"__"+c.name
        c.remove(*c.labels)                      # only top-level text is kept
        out.add(c)
core=gdstk.Cell("core"); out.add(core)
u=1e-3
def ref(top,x,y,rot=0,xr=False,name=None): core.add(gdstk.Reference(tops[top],(x*u,y*u),rotation=rot,x_reflection=xr))
Y=R.Y; W=R.W
ref("pla",0,Y["PLA"])
for s in range(3): ref("ckbuf",s*W,Y["AUX"])
for row in ("CTL","ACC1","ACC2","BUSL"): ref("latch8",0,Y[row])
ref("shifter8",R.DW,Y["SH"],rot=math.pi,xr=True)          # mirrored about the y axis: bit 7 on the left
ref("tdrv8",0,Y["TDRV"]); ref("mux3_8",0,Y["MUX"])
ref("ps6_adder_sub_8bit",R.ADD_OX,R.ADD_OY,xr=True)         # mirrored about the x axis
ref("ps8_mem",R.MEM_X,R.MEM_Y)
for lay,v in R.RTS.items():
    l,d=L(lay)
    for r,n in sorted(set(v)): core.add(gdstk.rectangle((r[0]*u,r[1]*u),(r[2]*u,r[3]*u),layer=l,datatype=d))
for t,lay,x,y in R.LABELS:
    l,d=L(lay,"pin"); core.add(gdstk.Label(t,(x*u,y*u),layer=l,texttype=d))
out.write_gds("core.gds")
# ---- self check: flattened GDS metal == placement model + routes
S,labs,bb=load("core.gds","core")
ok=True
for lay in ("M1","M2","M3","M4","VIA1","VIA2","VIA3"):
    exp=set(r[:4] for r in R.OB.get(lay,[]))|set(R.VB.get(lay,[]))|set(r for r,n in R.RTS.get(lay,[]))
    got=set(S.get(lay,[]))
    # routes may merge with nothing (rect polygons stay rects), compare sets
    if exp!=got: ok=False; print("MISMATCH",lay,len(exp-got),len(got-exp),sorted(exp-got)[:3],sorted(got-exp)[:3])
print("gds == model:",ok," bbox um:",[v/1000 for v in bb]," labels:",len(labs))
# ---- LVS source netlist
def ext(path,tag):
    txt=open(path).read().replace("\n+"," ")
    blocks=re.findall(r"^\.SUBCKT .*?^\.ENDS",txt,flags=re.S|re.M)
    return [(b.split()[1],b) for b in blocks]
E={t:ext(p,t) for t,p in (("A","../res/r6/ext_adder8/adder8.sp"),("S","../res/r7/ext_shifter8/shifter8.sp"),("M","../res/r6/ext_ps8_mem/ps8_mem.sp"))}
common=set(n for n,_ in E["A"])&set(n for n,_ in E["S"])&set(n for n,_ in E["M"])
cdl=["* core: 8-bit accumulator datapath, LVS source (my cells: generator netlists; adder, shifter, memory: netlists extracted from their verified layouts)",".GLOBAL VDD GND"]
for f in ("latch8","mux3_8","tdrv8","pla","ckbuf"): cdl.append(open("../lay/%s.cdl"%f).read())
for t,bl in E.items():
    names=[n for n,_ in bl if n not in common]
    for n,b in bl:
        if n in common: continue
        lines=[]
        for ln in b.split("\n"):
            tk=ln.split()
            if tk and tk[0]==".SUBCKT": tk[1]=t+"_"+tk[1]
            elif tk and tk[0][0] in "xX":
                k=next((i for i,x in enumerate(tk) if x.startswith("$") or "=" in x),len(tk))-1
                assert tk[k] in names,(tk[k],ln[:80]); tk[k]=t+"_"+tk[k]
            lines.append(" ".join(tk))
        cdl.append("\n".join(lines))
bus=lambda p:" ".join("%s%d"%(p,b) for b in range(7,-1,-1))
bu=lambda p:" ".join("%s%d"%(p,b) for b in range(8))
ctlD=" ".join("p_"+s for s in R.CTLSIG); ctlQ=" ".join("l_"+s for s in R.CTLSIG)
top=["",".SUBCKT core phi1 phi2 instr0 instr1 instr2 instr3 instr4 instr5 "+bu("bus")+" loadbus storebus overflow VDD GND",
 "XPLA instr0 instr1 instr2 instr3 instr4 instr5 p_sub p_madd p_mmem p_msh drv_enable mem_write mem_read p_byp loadbus storebus p_sa2 p_sa1 p_sa0 VDD GND pla",
 "XCK1 phi1 ckb1 ck1 VDD GND ckbuf","XCK2 phi2 ckb2 ck2 VDD GND ckbuf","XEN drv_enable enb en VDD GND ckbuf",
 "XCTL %s %s ck1 ckb1 VDD GND latch8"%(ctlD,ctlQ),
 "XSH GND %s VDD l_sa2 l_sa1 l_sa0 %s S_shifter8"%(bu("acc1_"),bu("sh")),
 "XACC1 %s %s ck1 ckb1 VDD GND latch8"%(bus("acc"),bus("acc1_")),
 "XACC2 %s %s ck2 ckb2 VDD GND latch8"%(bus("mo"),bus("acc")),
 "XTDRV %s %s en enb VDD GND tdrv8"%(bus("acc"),bus("bus")),
 "XBUSL %s %s ck1 ckb1 VDD GND latch8"%(bus("bus"),bus("bl")),
 "XMUX %s %s %s %s l_madd l_mmem l_msh VDD GND mux3_8"%(bus("sum"),bus("bl"),bus("sh"),bus("mo")),
 "XADD cout l_sub GND VDD overflow "+" ".join("bl%d sh%d sum%d"%(b,b,b) for b in range(7,-1,-1))+" A_ps6_adder_sub_8bit",
 "XMEM ck1 VDD GND mem_read mem_write instr5 ck2 instr3 instr4 "+bu("bus")+" M_ps8_mem",".ENDS"]
txt="\n".join(cdl+top)+"\n"
txt=re.sub(r"\b(instr|bus)(\d)\b",r"\1<\2>",txt)
open("core.cdl","w").write(txt)
print("cdl lines:",txt.count("\n")," subckts:",len(re.findall(r"^\.SUBCKT",txt,flags=re.M)), "dups:",[k for k,v in collections.Counter(re.findall(r"^\.SUBCKT (\S+)",txt,flags=re.M)).items() if v>1])
