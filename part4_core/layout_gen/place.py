#!/usr/bin/env python3
"""Core assembly: placement + routing (M2 horizontal in channels, M3 vertical, M4 for memory power) with a built-in spacing checker.
Emits core.il (SKILL) and core.cdl (LVS source). Coordinates in nm."""
import sys, collections, numpy as np
from geo import load, flood
W=9790; H=10895; DW=8*W
SP={"M1":90,"M2":100,"M3":100,"M4":100}
# ---------------------------------------------------------------- placement (bottom -> top)
CH=dict(c0=4200,c1=6600,c2=4800,c3=3000,c4=3000,c5=3300,c6=4800,c7=3600,c8=3600)
Y={}; y=0
Y["PLA"]=0; y=H+CH["c0"]; Y["AUX"]=y; y+=H+CH["c1"]; Y["CTL"]=y; y+=H+CH["c2"]; Y["SH"]=y; y+=32890+CH["c3"]
Y["ACC1"]=y; y+=H+CH["c4"]; Y["ACC2"]=y; y+=H+CH["c5"]; Y["TDRV"]=y; y+=H+CH["c6"]; Y["BUSL"]=y; y+=H+CH["c7"]
Y["MUX"]=y; y+=H+CH["c8"]; Y["ADD"]=y
ADD_OX=DW-86565; ADD_OY=Y["ADD"]-14870            # adder is placed MX: (x,y) -> (ADD_OX+x, ADD_OY-y)
MEM_X=88600; MEM_Y=Y["BUSL"]+600                  # memory to the right, bottom edge just above the bus channel
CHY={"c0":(H,Y["AUX"]),"c1":(Y["AUX"]+H,Y["CTL"]),"c2":(Y["CTL"]+H,Y["SH"]),"c3":(Y["SH"]+32890,Y["ACC1"]),"c4":(Y["ACC1"]+H,Y["ACC2"]),
     "c5":(Y["ACC2"]+H,Y["TDRV"]),"c6":(Y["TDRV"]+H,Y["BUSL"]),"c7":(Y["BUSL"]+H,Y["MUX"]),"c8":(Y["MUX"]+H,Y["ADD"])}
def track(ch,i): return CHY[ch][0]+600+300*i
VDDX=(79800,80800); GNDX=(81600,82600)
LT=lambda t: -4500-400*t        # left trunk x
RT=lambda t: 84200+400*t        # right trunk x
# ---------------------------------------------------------------- obstacles
OB=collections.defaultdict(list); VB=collections.defaultdict(list); INST=[]      # layer -> [(x0,y0,x1,y1,net)]
def place(gds,top,tf,netmap,layers=("M1","M2","M3","M4")):
    S,labs,bb=load(gds,top); tag={}
    for text,lay,lx,ly in labs:
        if text in netmap and lay in S:
            for sh in flood(S,lay,(lx,ly)): tag[sh]=netmap[text]
    for lay in layers:
        for r in S.get(lay,[]):
            (a,b),(c,d)=tf(r[0],r[1]),tf(r[2],r[3])
            OB[lay].append((min(a,c),min(b,d),max(a,c),max(b,d),tag.get((lay,r))))
    for lay in ("VIA1","VIA2","VIA3"):
        for r in S.get(lay,[]):
            (a,b),(c,d)=tf(r[0],r[1]),tf(r[2],r[3]); VB[lay].append((min(a,c),min(b,d),max(a,c),max(b,d)))
    INST.append((gds,top,tf(0,0)))
    return S,labs,tag
def T(ox,oy): return lambda x,y:(ox+x,oy+y)
bits=range(8); xs=lambda b:(7-b)*W
def rowmap(pfx,pins,ctl): 
    m={"%s<%d>"%(p,b):"%s%d"%(g,b) for p,g in pins.items() for b in bits}; m.update(ctl); m.update(VDD="VDD",GND="GND"); return m
place("pla.gds","pla",T(0,Y["PLA"]),dict({"I%d"%k:"instr%d"%k for k in range(6)},SUBTRACT="p_sub",MUX_ADD="p_madd",MUX_MEM="p_mmem",MUX_SH="p_msh",
      DRV_ENABLE="drv_enable",MEM_WRITE="mem_write",MEM_READ="mem_read",SHIFT_BYPASS="p_byp",LOAD_BUS="loadbus",STORE_BUS="storebus",SA2="p_sa2",SA1="p_sa1",SA0="p_sa0",VDD="VDD",GND="GND"))
for s,(i,o,ob) in enumerate((("phi1","ck1","ckb1"),("phi2","ck2","ckb2"),("drv_enable","en","enb"))):
    place("ckbuf.gds","ckbuf",T(s*W,Y["AUX"]),dict(IN=i,CK=o,CKB=ob,VDD="VDD",GND="GND"))
CTLSIG=["sub","madd","mmem","msh","byp","sa2","sa1","sa0"]       # latch slot i (left to right) = bit 7-i of latch8
cm={}
for i,sg in enumerate(CTLSIG): cm["D<%d>"%(7-i)]="p_"+sg; cm["Q<%d>"%(7-i)]="l_"+sg
cm.update(CLK="ck1",CLKB="ckb1",VDD="VDD",GND="GND"); place("latch8.gds","latch8",T(0,Y["CTL"]),cm)
place("shifter8.gds","shifter8",lambda x,y:(DW-x,Y["SH"]+y),dict({"in<%d>"%b:"acc1_%d"%b for b in bits},**{"out<%d>"%b:"sh%d"%b for b in bits},**{"sa<2>":"l_sa2","sa<1>":"l_sa1","sa<0>":"l_sa0","VDD":"VDD","GND":"GND"}))
place("latch8.gds","latch8",T(0,Y["ACC1"]),rowmap("",{"D":"acc","Q":"acc1_"},dict(CLK="ck1",CLKB="ckb1")))
place("latch8.gds","latch8",T(0,Y["ACC2"]),rowmap("",{"D":"mo","Q":"acc"},dict(CLK="ck2",CLKB="ckb2")))
place("tdrv8.gds","tdrv8",T(0,Y["TDRV"]),rowmap("",{"IN":"acc","OUT":"bus"},dict(EN="en",ENB="enb")))
place("latch8.gds","latch8",T(0,Y["BUSL"]),rowmap("",{"D":"bus","Q":"bl"},dict(CLK="ck1",CLKB="ckb1")))
place("mux3_8.gds","mux3_8",T(0,Y["MUX"]),rowmap("",{"A":"sum","B":"bl","C":"sh","Y":"mo"},dict(S0="l_madd",S1="l_mmem",S2="l_msh")))
ADDTF=lambda x,y:(ADD_OX+x,ADD_OY-y)
SA,LA,TA=place("adder8.gds","ps6_adder_sub_8bit",ADDTF,dict({"A%d"%b:"sh%d"%b for b in bits},**{"B%d"%b:"bl%d"%b for b in bits},**{"S%d"%b:"sum%d"%b for b in bits},SUB="l_sub",OVERFLOW="overflow",VDD="VDD",GND="GND"))
# memory: blocked as a whole on M2..M4 (only its edge pins are touched)
mm={"phi1":"ck1","phi2":"ck2","mem_read":"mem_read","mem_write":"mem_write","addr<0>":"instr3","addr<1>":"instr4","addr<2>":"instr5","vdd!":"VDD","gnd!":"GND"}
mm.update({"iobus<%d>"%b:"bus%d"%b for b in bits}); place("ps8_mem.gds","ps8_mem",T(MEM_X,MEM_Y),mm)
NP={l:np.array([r[:4] for r in v],dtype=np.int64).reshape(-1,4) for l,v in OB.items()}
NT={l:np.array([r[4] if r[4] else "" for r in v],dtype=object) for l,v in OB.items()}
