#!/usr/bin/env python3
"""Layout generator for the core cells (TSMC 65 nm), bit-slice footprint 9.79 x 10.895 um, same style as ps7/mux2.
All coordinates in nm. Emits <cell>.il (SKILL, run in batch Virtuoso) and <cell>.cdl (LVS source)."""
W,H=9790,10895
NY,PY=1000,7400            # nMOS / pMOS row origins (bottom of active)
HEAD='''procedure(R(l p x0 y0 x1 y1) dbCreateRect(cv list(l p) list(list(x0*0.001 y0*0.001) list(x1*0.001 y1*0.001))))
procedure(V(n x y) dbCreateVia(cv techFindViaDefByName(tf n) list(x*0.001 y*0.001) "R0"))
procedure(D(c nm x y w l) dbCreateParamInst(cv dbOpenCellViewByType("tsmcN65" c "layout") nm list(x*0.001 y*0.001) "R0" 1 list(list("w" "string" w) list("l" "string" l))))
procedure(I(c nm x y) dbCreateInst(cv dbOpenCellViewByType("core" c "layout") nm list(x*0.001 y*0.001) "R0"))
procedure(T(n x y lay) dbCreateLabel(cv list(lay "pin") list(x*0.001 y*0.001) n "centerCenter" "R0" "roman" 0.1))
unless(ddGetObj("core") ddCreateLib("core" "./core") techBindTechFile(ddGetObj("core") "tsmcN65"))
'''
class Cell:
    def __init__(s,name,width=W):
        s.name=name; s.w=width; s.o=[]; s.nd=0
    def R(s,lay,x0,y0,x1,y1,pur="drawing"): s.o.append('R("%s" "%s" %d %d %d %d)'%(lay,pur,x0,y0,x1,y1))
    def m1(s,x0,y0,x1,y1): s.R("M1",x0,y0,x1,y1)
    def m2(s,x0,y0,x1,y1): s.R("M2",x0,y0,x1,y1)
    def po(s,x0,y0,x1,y1): s.R("PO",x0,y0,x1,y1)
    def V(s,n,x,y): s.o.append('V("%s" %d %d)'%(n,x,y))
    def pc(s,x,y,m2=False):
        s.V("M1_PO",x,y); s.m1(x-90,y-120,x+90,y+120)      # M1 patch: min-area rule M1.A.1 (0.042 um2)
        if m2: s.V("M2_M1",x,y)
    def T(s,n,x,y,lay="M1"): s.o.append('T("%s" %d %d "%s")'%(n,x,y,lay))
    def dev(s,typ,x0,w,l=60,y=None):
        """typ 'n'/'p'; x0 = left edge of gate; w,l in nm. Returns dict of geometry."""
        oy=(NY if typ=="n" else PY) if y is None else y; s.nd+=1
        s.o.append('D("%s" "M%d" %d %d "%gu" "%gu")'%("nch" if typ=="n" else "pch",s.nd,x0,oy,w/1000.0,l/1000.0))
        return dict(x0=x0,oy=oy,w=w,l=l,sx=(x0-145,x0-55),dx=(x0+l+55,x0+l+145),top=oy+w,bot=oy)
    def frame(s,nwell_y=6900,np_box="auto"):
        if np_box=="auto": np_box=(595,660,8305,7060) if s.w==W else (245,660,s.w-245,7060)
        s.m1(0,0,s.w,300); s.m1(0,H-300,s.w,H)
        s.R("OD",300,65,s.w-290,235); s.R("PP",170,-65,s.w-160,365)
        s.R("OD",300,H-235,s.w-290,H-65); s.R("NP",170,H-365,s.w-160,H+65)
        x=355
        while x+90<=s.w-290-40:
            s.R("CO",x,105,x+90,195); s.R("CO",x,H-195,x+90,H-105); x+=400
        s.R("NW",0,nwell_y,s.w,H+205)
        if np_box: s.R("NP",*np_box)
        s.T("GND",s.w//2+5,150); s.T("VDD",s.w//2+5,H-150)
    def rail(s,typ,xs,d):
        """strap terminal column xs=(xl,xr) of device d to its supply rail"""
        if typ=="n": s.m1(xs[0],300,xs[1],d["oy"]+50)
        else: s.m1(xs[0],d["top"]-50,xs[1],H-300)
    def skill(s):
        return HEAD+'cv=dbOpenCellViewByType("core" "%s" "layout" "maskLayout" "w")\ntf=techGetTechFile(cv)\n'%s.name+"\n".join(s.o)+"\ndbSave(cv)\n"

def latch():
    c=Cell("latch"); c.frame()
    X=[900,2300,3700,5100,6500]
    wn=[400,200,200,400,600]; wp=[600,300,300,800,1200]
    N=[c.dev("n",x,w) for x,w in zip(X,wn)]; P=[c.dev("p",x,w) for x,w in zip(X,wp)]
    YN,YP=(1050,1150),(7500,7600)           # lateral M1 bands inside the device rows
    def vert(xc): c.m1(xc-50,YN[0],xc+50,YP[1])
    def stub(xa,xb):
        c.m1(xa,YN[0],xb,YN[1]); c.m1(xa,YP[0],xb,YP[1])
    # d : left channel + stubs to col0 source
    vert(400); stub(350,845); c.T("D",400,4300)
    # x : col0 drain <-> col1 source, vertical in gap0, M2 jumper to I1 gate (col3)
    stub(1015,2245); vert(1305); c.V("M2_M1",1305,5200); c.m2(1215,5150,5220,5250)
    # fb : col1 drain <-> col2 left terminal, vertical in gap1
    stub(2415,3645); vert(2705)
    # qb : col3 drain, vertical in gap3, M1 track y=4600 to gates of col2 (IF) and col4 (I2)
    stub(5215,5555); vert(5505); c.m1(3645,4550,6615,4650)
    # q : col4 drain, vertical in gap4
    stub(6615,6955); vert(6905); c.T("Q",6905,4300)
    # supplies
    for k,side in ((2,"dx"),(3,"sx"),(4,"sx")):
        c.rail("n",N[k][side],N[k]); c.rail("p",P[k][side],P[k])
    # clock tracks (M2, full width) and the M1 strap joining the two clk tracks
    c.m2(0,2750,W,2850); c.m2(0,3350,W,3450); c.m2(0,3950,W,4050)
    c.m1(1755,2710,1855,4090); c.V("M2_M1",1805,2800); c.V("M2_M1",1805,4000)
    # gates
    c.po(900,N[0]["top"],960,2800); c.pc(930,2800,True)        # TGin n : clk
    c.po(900,3400,960,PY); c.pc(930,3400,True)                 # TGin p : clkb
    c.po(2300,N[1]["top"],2360,3400); c.pc(2330,3400,True)     # TGfb n : clkb
    c.po(2300,4000,2360,PY); c.pc(2330,4000,True)              # TGfb p : clk
    c.po(3700,N[2]["top"],3760,PY); c.pc(3730,4600)            # IF gate : qb
    c.po(5100,N[3]["top"],5160,PY); c.pc(5130,5200,True)       # I1 gate : x
    c.po(6500,N[4]["top"],6560,PY); c.pc(6530,4600)            # I2 gate : qb
    c.T("CLK",930,2800); c.T("CLKB",930,3400)
    cdl=""".SUBCKT latch D Q CLK CLKB VDD GND
MN1 D CLK X GND nch l=60n w=400n
MP1 D CLKB X VDD pch l=60n w=600n
MN2 X CLKB FB GND nch l=60n w=200n
MP2 X CLK FB VDD pch l=60n w=300n
MNF FB QB GND GND nch l=60n w=200n
MPF FB QB VDD VDD pch l=60n w=300n
MN3 QB X GND GND nch l=60n w=400n
MP3 QB X VDD VDD pch l=60n w=800n
MN4 Q QB GND GND nch l=60n w=600n
MP4 Q QB VDD VDD pch l=60n w=1.2u
.ENDS
"""
    return c,cdl

def mux3():
    c=Cell("mux3"); c.frame()
    X=[900,2300,3700,5100,6500]
    N=[c.dev("n",x,600) for x in X]
    P3=c.dev("p",X[3],400); P4=c.dev("p",X[4],1200); K=c.dev("p",4300,150,l=120)
    YN,YP=(1050,1150),(7500,7600)
    # inputs a,b,c : source straps brought down toward the GND rail as pins
    for k,nm in enumerate("ABC"):
        c.m1(X[k]-145,450,X[k]-55,1050); c.T(nm,X[k]-100,600)
    # z : three pass-gate drains joined on an M1 track at y=2200, to the I1 gate and the keeper drain
    for k in range(3): c.m1(X[k]+115,1550,X[k]+205,2250)
    c.m1(1015,2150,5220,2250); c.pc(5130,2200)
    c.m1(3950,7420,4245,7520); c.m1(3950,2150,4050,7520)
    # zb : I1 output, vertical in gap3, track y=5800 to keeper gate and I2 gate
    c.m1(5215,YN[0],5555,YN[1]); c.m1(5215,YP[0],5555,YP[1]); c.m1(5455,YN[0],5555,YP[1])
    c.m1(4270,5750,6620,5850); c.pc(4360,5800); c.pc(6530,5800); c.po(4300,5800,4420,PY)
    # y : I2 output
    c.m1(6615,YN[0],6955,YN[1]); c.m1(6615,YP[0],6955,YP[1]); c.m1(6855,YN[0],6955,YP[1]); c.T("Y",6905,4300)
    # supplies
    c.R("PP",3995,7060,5465,8140)                      # merge keeper and I1 p+ implants (PP.S.1)
    c.rail("n",N[3]["sx"],N[3]); c.rail("p",P3["sx"],P3); c.rail("n",N[4]["sx"],N[4]); c.rail("p",P4["sx"],P4); c.rail("p",K["dx"],K)
    # select tracks (M2, full width) and gates
    for k,y in enumerate((2800,3400,4000)):
        c.m2(0,y-50,W,y+50); c.po(X[k],N[k]["top"],X[k]+60,y); c.pc(X[k]+30,y,True); c.T("S%d"%k,X[k]+30,y)
    c.po(X[3],N[3]["top"],X[3]+60,PY); c.po(X[4],N[4]["top"],X[4]+60,PY)
    cdl=""".SUBCKT mux3 A B C S0 S1 S2 Y VDD GND
MA A S0 Z GND nch l=60n w=600n
MB B S1 Z GND nch l=60n w=600n
MC C S2 Z GND nch l=60n w=600n
MK Z ZB VDD VDD pch l=120n w=150n
MN1 ZB Z GND GND nch l=60n w=600n
MP1 ZB Z VDD VDD pch l=60n w=400n
MN2 Y ZB GND GND nch l=60n w=600n
MP2 Y ZB VDD VDD pch l=60n w=1.2u
.ENDS
"""
    return c,cdl

def tdrv():
    c=Cell("tdrv"); c.frame()
    X=[900,2300,3700,5100,6500]
    N=[c.dev("n",x,w) for x,w in zip(X,[600,600,300,300,1200])]
    P=[c.dev("p",x,w) for x,w in zip(X,[600,600,1200,1200,2400])]
    YN,YP=(1050,1150),(7500,7600)
    def sn(a,b): c.m1(a,YN[0],b,YN[1])
    def sp(a,b): c.m1(a,YP[0],b,YP[1])
    def vert(xc): c.m1(xc-50,YN[0],xc+50,YP[1])
    # NAND (col0 = EN, col1 = IN): n series, p parallel
    c.rail("n",N[0]["sx"],N[0]); sn(1015,2245)                    # gnd ; n1
    sn(2415,2755); sp(2415,2755); vert(2705)                      # pg vertical in gap1
    sp(350,845); c.m1(350,6350,450,7600); c.m1(350,6350,2755,6450)   # pg from col0 pMOS, track y=6400
    sp(1015,2245); c.rail("p",P[0]["dx"],P[0])                    # vdd shared by the two pMOS
    c.V("M2_M1",2705,6400); c.m1(2475,6310,2795,6490); c.m2(2615,6350,6620,6450); c.pc(6530,6400,True); c.po(6500,6400,6560,PY)   # pg -> output pMOS gate (M2 jumper)
    # NOR (col2 = IN, col3 = ENB): n parallel, p series
    sn(3155,3645); c.m1(3155,YN[0],3255,2850)                     # ng from col2 nMOS
    sn(3815,5045); c.rail("n",N[2]["dx"],N[2])                    # gnd shared
    sn(5215,5555); sp(5215,5555); vert(5505)                      # ng vertical in gap3
    c.rail("p",P[2]["sx"],P[2]); sp(3815,5045)                    # vdd ; p1
    c.m1(3155,2750,6620,2850); c.pc(6530,2800); c.po(6500,N[4]["top"],6560,2800)   # ng track -> output nMOS gate
    # output stage
    c.rail("n",N[4]["sx"],N[4]); c.rail("p",P[4]["sx"],P[4])
    sn(6615,6955); sp(6615,6955); vert(6905); c.T("OUT",6905,4300)
    # gates
    for k in range(4): c.po(X[k],N[k]["top"],X[k]+60,PY)
    c.po(2300,4570,3760,4630); c.pc(3730,5200); c.T("IN",3730,5200)
    c.m2(0,3350,W,3450); c.m2(0,3950,W,4050)
    c.pc(930,3400,True); c.T("EN",930,3400); c.pc(5130,4000,True); c.T("ENB",5130,4000)
    cdl=""".SUBCKT tdrv IN EN ENB OUT VDD GND
MP1 PG IN VDD VDD pch l=60n w=600n
MP2 PG EN VDD VDD pch l=60n w=600n
MN1 PG IN N1 GND nch l=60n w=600n
MN2 N1 EN GND GND nch l=60n w=600n
MP3 P1 IN VDD VDD pch l=60n w=1.2u
MP4 NG ENB P1 VDD pch l=60n w=1.2u
MN3 NG IN GND GND nch l=60n w=300n
MN4 NG ENB GND GND nch l=60n w=300n
MPO OUT PG VDD VDD pch l=60n w=2.4u
MNO OUT NG GND GND nch l=60n w=1.2u
.ENDS
"""
    return c,cdl

def row(name,cell,pins,ctrl,cdl_cell):
    """8 abutted bit-slices; leftmost slice is bit 7. pins: per-bit (name,x,y); ctrl: shared (name,x,y)."""
    c=Cell(name,8*W)
    for i in range(8): c.o.append('I("%s" "B%d" %d 0)'%(cell,7-i,i*W))
    for i in range(8):
        for nm,x,y in pins: c.T("%s<%d>"%(nm,7-i),x+i*W,y)
    for nm,x,y in ctrl: c.T(nm,x,y)
    c.T("GND",4*W,150); c.T("VDD",4*W,H-150)
    pn=[p[0] for p in pins]; cn=[p[0] for p in ctrl]
    sub=cdl_cell.split("\n")[0].split()[2:]           # sub-cell port order
    L=[".SUBCKT %s %s %s VDD GND"%(name," ".join("%s<%d>"%(p,b) for p in pn for b in range(7,-1,-1))," ".join(cn))]
    for b in range(7,-1,-1):
        L.append("XB%d %s %s"%(b," ".join(("%s<%d>"%(q,b) if q in pn else q) for q in sub),cell))
    L.append(".ENDS")
    return c,cdl_cell+"\n".join(L)+"\n"

def rows():
    out=[]
    _,cl=latch(); out.append(row("latch8","latch",[("D",400,4300),("Q",6905,4300)],[("CLK",930,2800),("CLKB",930,3400)],cl))
    _,cm=mux3(); out.append(row("mux3_8","mux3",[("A",800,600),("B",2200,600),("C",3600,600),("Y",6905,4300)],[("S0",930,2800),("S1",2330,3400),("S2",3730,4000)],cm))
    _,ct=tdrv(); out.append(row("tdrv8","tdrv",[("IN",3730,5200),("OUT",6905,4300)],[("EN",930,3400),("ENB",5130,4000)],ct))
    return out

# ------------------------------------------------------------------ PLA (pseudo-NMOS NOR-NOR instruction decoder)
TERMS=[("100---",["drv_enable","mem_write"]),("111---",["mux_sh"]),("011---",["mux_mem","mem_read"]),
       ("101---",["mux_add","mem_read","shift_bypass"]),("001---",["mux_sh","mem_write","shift_bypass","load_bus"]),
       ("110---",["subtract","mux_add","mem_read","shift_bypass"]),("-00---",["mux_sh","shift_bypass"]),
       ("010---",["mux_sh","mem_read","shift_bypass","store_bus"]),
       ("1111--",["sa2"]),("111-1-",["sa1"]),("111--1",["sa0"])]       # shift amount gated by the SHIFT opcode
OUTS=["subtract","mux_add","mux_mem","mux_sh","drv_enable","mem_write","mem_read","shift_bypass","load_bus","store_bus","sa2","sa1","sa0"]
NI=len(TERMS[0][0])
YN,YP=(1050,1150),(7500,7600)

def _load(c,x0):
    """grounded-gate pMOS load (w=0.15u, l=0.45u) at x0; returns x-range of its drain/pin column"""
    d=c.dev("p",x0,150,l=450)
    c.rail("p",d["sx"],d)
    c.m1(d["dx"][0],510,d["dx"][1],7450)                                   # drain column = pin, stub down to y=450
    xc=x0+225; c.po(x0,6315,x0+450,PY); c.pc(xc,6400); c.m1(xc-50,300,xc+50,6400)   # gate tied to GND rail
    return d["dx"]

def _inv(c,x0,wn,wp,ypad,xch,ybot=None):
    """inverter at x0, gate pad at ypad, output vertical in channel xch (optionally brought down to ybot as a pin stub)"""
    n=c.dev("n",x0,wn); p=c.dev("p",x0,wp)
    c.rail("n",n["sx"],n); c.rail("p",p["sx"],p)
    c.po(x0,n["top"],x0+60,PY); c.pc(x0+30,ypad)
    c.m1(n["dx"][0],YN[0],xch+50,YN[1]); c.m1(p["dx"][0],YP[0],xch+50,YP[1]); c.m1(xch-50,ybot if ybot is not None else YN[0],xch+50,YP[1])

def plain():
    c=Cell("plain",2800); c.frame()
    _inv(c,600,600,1200,5200,1050,510); c.T("IN",630,5200)                 # in -> ib
    _inv(c,1900,600,1200,4600,2350,510); c.m1(1000,4550,2020,4650)         # ib -> it
    c.T("IB",1050,600); c.T("IT",2350,600)
    return c,""".SUBCKT plain IN IB IT VDD GND
MN1 IB IN GND GND nch l=60n w=600n
MP1 IB IN VDD VDD pch l=60n w=1.2u
MN2 IT IB GND GND nch l=60n w=600n
MP2 IT IB VDD VDD pch l=60n w=1.2u
.ENDS
"""
def pload():
    c=Cell("pload",1400); c.frame(); dx=_load(c,400); c.T("P",(dx[0]+dx[1])//2,600)
    return c,""".SUBCKT pload P VDD GND
ML P GND VDD VDD pch l=450n w=150n
.ENDS
"""
def pout():
    c=Cell("pout",2800); c.frame(); dx=_load(c,400); c.T("OUTB",(dx[0]+dx[1])//2,600)
    _inv(c,1900,600,1200,4600,2305); c.m1(dx[0],4550,2020,4650); c.T("OUT",2305,4300)
    return c,""".SUBCKT pout OUTB OUT VDD GND
ML OUTB GND VDD VDD pch l=450n w=150n
MN OUT OUTB GND GND nch l=60n w=600n
MP OUT OUTB VDD VDD pch l=60n w=1.2u
.ENDS
"""
def pla():
    XL=2800*NI; XO=XL+1400*len(TERMS)                       # first product-load slot, first output slot
    c=Cell("pla",XO+2800*len(OUTS))
    for k in range(NI): c.o.append('I("plain" "XI%d" %d 0)'%(k,2800*k))
    for k in range(len(TERMS)): c.o.append('I("pload" "XL%d" %d 0)'%(k,XL+1400*k))
    for j in range(len(OUTS)): c.o.append('I("pout" "XO%d" %d 0)'%(j,XO+2800*j))
    yp=[-1200-1400*k for k in range(len(TERMS))]; yo=[-1900-1400*j for j in range(len(OUTS))]
    cdl=[".SUBCKT pla %s %s VDD GND"%(" ".join("I%d"%k for k in range(NI))," ".join(OUTS))]
    for k in range(NI): cdl.append("XI%d I%d IB%d IT%d VDD GND plain"%(k,k,k,k))
    for k in range(len(TERMS)): cdl.append("XL%d P%d VDD GND pload"%(k,k))
    for j,o in enumerate(OUTS): cdl.append("XO%d OB%d %s VDD GND pout"%(j,j,o))
    def drop(x,ylo):
        """pin stub at (x,600) in the periphery row -> M2 jumper over the GND rail -> M1 down to ylo"""
        c.V("M2_M1",x,600); c.m2(x-50,-610,x+50,690); c.V("M2_M1",x,-520); c.m1(x-90,-640,x+90,-400)
        if ylo< -640: c.m1(x-50,ylo-90,x+50,-520)
    def nfet(x0,yline,g,dnet):
        d=c.dev("n",x0,400,y=yline-200); c.V("M2_M1",x0+160,yline)
        cdl.append("MA%d %s %s GND GND nch l=60n w=400n"%(c.nd,dnet,g)); return d
    # AND plane: columns ib_k / it_k under the input buffers
    acol={}
    for k in range(NI):
        acol[("b",k)]=2800*k+1050-125; acol[("t",k)]=2800*k+2350-125
    used={}
    for t,(cube,_) in enumerate(TERMS):
        for k,ch in enumerate(cube):
            if ch=="-": continue
            key=("b",k) if ch=="1" else ("t",k); x0=acol[key]
            nfet(x0,yp[t],("IB%d" if ch=="1" else "IT%d")%k,"P%d"%t); used.setdefault(key,[]).append(yp[t])
    for key,x0 in acol.items():
        ys=used.get(key,[])
        if not ys: continue
        ylo=min(ys)-200
        c.po(x0,ylo-140,x0+60,-435); c.R("PO",x0,-605,x0+210,-435); c.V("M1_PO",x0+125,-520)     # poly column + top contact
        drop(x0+125,0)
        c.m1(x0-145,ylo-10,x0-55,100)                                                           # GND column strap
    # OR plane: column k under product-load slot k, rows = outputs
    for k in range(len(TERMS)):
        xs=XL+1400*k; x0=xs+300; ys=[]
        for j,o in enumerate(OUTS):
            if o in TERMS[k][1]: nfet(x0,yo[j],"P%d"%k,"OB%d"%j); ys.append(yo[j])
        ylo=min(ys+[yp[k]])-340; yhi=max(ys+[yp[k]])+340
        c.po(x0,ylo,x0+60,yhi); c.R("PO",x0,yp[k]-85,x0+210,yp[k]+85); c.pc(x0+125,yp[k],True)   # product line k -> poly column k
        c.m1(x0-145,min(ys)-210,x0-55,100)
        drop(xs+950,yp[k]); c.V("M2_M1",xs+950,yp[k])
        c.m2(800,yp[k]-50,xs+1040,yp[k]+50)                                                      # product line k
    for j,o in enumerate(OUTS):
        xs=XO+2800*j; drop(xs+950,yo[j]); c.V("M2_M1",xs+950,yo[j])
        c.m2(XL+100,yo[j]-50,xs+1040,yo[j]+50)                                                   # output-bar line j
        c.T(o.upper(),xs+2305,4300)
    for k in range(NI): c.T("I%d"%k,2800*k+630,5200)
    c.R("NP",400,yo[-1]-700,XL+1400*len(TERMS),-250)
    c.T("GND",c.w//2,150); c.T("VDD",c.w//2,H-150)
    hdr=cdl[0].replace(" ".join(OUTS)," ".join(o.upper() for o in OUTS))
    body=[l if not l.startswith("XO") else l.split()[0]+" "+l.split()[1]+" "+l.split()[2].upper()+" VDD GND pout" for l in cdl[1:]]
    subs=plain()[1]+pload()[1]+pout()[1]
    return c,subs+hdr+"\n"+"\n".join(body)+"\n.ENDS\n"

def ckbuf():
    """clock / enable buffer: IN -> CKB (inverted) -> CK (true); each inverter is 2 x (2.4u / 1.2u)"""
    c=Cell("ckbuf"); c.frame()
    X=[900,2300,3700,5100]
    N=[c.dev("n",x,1200) for x in X]; P=[c.dev("p",x,2400) for x in X]
    for a_,xch,side in ((0,1305,None),(2,4105,None)):
        l,r=N[a_],N[a_+1]
        c.rail("n",l["sx"],l); c.rail("p",P[a_]["sx"],P[a_]); c.rail("n",r["dx"],r); c.rail("p",P[a_+1]["dx"],P[a_+1])
        c.m1(l["dx"][0],YN[0],r["sx"][1],YN[1]); c.m1(l["dx"][0],YP[0],r["sx"][1],YP[1]); c.m1(xch-50,YN[0],xch+50,YP[1])
        c.po(X[a_],l["top"],X[a_]+60,PY); c.po(X[a_+1],r["top"],X[a_+1]+60,PY); c.po(X[a_],5770,X[a_+1]+60,5830)
    c.pc(930,5200); c.T("IN",930,5200)
    c.pc(3730,4600); c.m1(1255,4550,3820,4650)
    c.T("CKB",1305,3000); c.T("CK",4105,3000)
    return c,""".SUBCKT ckbuf IN CKB CK VDD GND
MN1 CKB IN GND GND nch l=60n w=1.2u
MN2 CKB IN GND GND nch l=60n w=1.2u
MP1 CKB IN VDD VDD pch l=60n w=2.4u
MP2 CKB IN VDD VDD pch l=60n w=2.4u
MN3 CK CKB GND GND nch l=60n w=1.2u
MN4 CK CKB GND GND nch l=60n w=1.2u
MP3 CK CKB VDD VDD pch l=60n w=2.4u
MP4 CK CKB VDD VDD pch l=60n w=2.4u
.ENDS
"""

if __name__=="__main__":
    import sys
    for f in (latch,mux3,tdrv,plain,pload,pout,pla,ckbuf):
        c,cdl=f(); open(c.name+".il","w").write(c.skill()+"exit()\n"); open(c.name+".cdl","w").write(cdl); print("wrote",c.name)
    for c,cdl in rows():
        open(c.name+".il","w").write(c.skill()+"exit()\n"); open(c.name+".cdl","w").write(cdl); print("wrote",c.name)
