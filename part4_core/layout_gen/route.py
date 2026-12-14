#!/usr/bin/env python3
"""Core routing: M2 horizontal tracks in channels, M3 vertical feedthroughs, M3/M4 power. Built-in spacing checker."""
import collections, numpy as np
from place import *
SP={"M1":90,"M2":100,"M3":100,"M4":100}
Y8=Y["MUX"]+H+2400
NP={l:np.array([r[:4] for r in v],dtype=np.int64).reshape(-1,4) for l,v in OB.items()}
NT={l:np.array([r[4] if r[4] else "" for r in v],dtype=object) for l,v in OB.items()}
RTS=collections.defaultdict(list)     # layer -> [(rect, net)]   (metals and vias I add)
ERR=[]; LABELS=[]
def conflicts(lay,r,net,sp=None):
    sp=SP[lay] if sp is None else sp; out=[]
    a=NP.get(lay)
    if a is not None and len(a):
        m=(a[:,0]<r[2]+sp)&(a[:,2]>r[0]-sp)&(a[:,1]<r[3]+sp)&(a[:,3]>r[1]-sp)
        for i in np.nonzero(m)[0]:
            if NT[lay][i]!=net: out.append(("blk",tuple(int(v) for v in a[i]),NT[lay][i]))
    for q,n in RTS[lay]:
        if n!=net and q[0]<r[2]+sp and q[2]>r[0]-sp and q[1]<r[3]+sp and q[3]>r[1]-sp: out.append(("rt",q,n))
    return out
def add(lay,r,net,chk=True):
    r=(min(r[0],r[2]),min(r[1],r[3]),max(r[0],r[2]),max(r[1],r[3]))
    if chk and lay in SP:
        c=conflicts(lay,r,net)
        if c: ERR.append((lay,r,net,c[:2]))
    RTS[lay].append((r,net))
def m2(y,xa,xb,net): add("M2",(min(xa,xb)-50,y-50,max(xa,xb)+50,y+50),net)
def m3(x,ya,yb,net): add("M3",(x-50,min(ya,yb)-50,x+50,max(ya,yb)+50),net)
def sq(x,y,h): return (x-h,y-h,x+h,y+h)
def via1(x,y,net,m1pad=True):
    add("VIA1",sq(x,y,50),net)
    if m1pad: add("M1",sq(x,y,90),net)
def via2(x,y,net,m2pad=True,m3pad=True):
    add("VIA2",sq(x,y,50),net)
    if m2pad: add("M2",sq(x,y,90),net)
    if m3pad: add("M3",sq(x,y,90),net)
def via3(x,y,net,m3pad=True):
    add("VIA3",sq(x,y,50),net); add("M4",sq(x,y,90),net)
    if m3pad: add("M3",sq(x,y,90),net)
def m4v(x,ya,yb,net): add("M4",(x-50,min(ya,yb)-50,x+50,max(ya,yb)+50),net)
def stack(x,y,net,xa=None,m1pad=True):
    """M1->M2->M3 stack; VIA1 at xa (default x), VIA2 at x, one M2 pad (min area 0.052 um2)"""
    xa=x if xa is None else xa
    via1(xa,y,net,m1pad); via2(x,y,net,m2pad=False)
    add("M2",(min(x,xa)-100,y-150,max(x,xa)+100,y+150),net)
def stack_ok(x,y,net,xa=None,yto=None):
    xa=x if xa is None else xa
    if conflicts("M1",sq(xa,y,90),net) or conflicts("M2",(min(x,xa)-100,y-150,max(x,xa)+100,y+150),net) or conflicts("M3",sq(x,y,90),net): return False
    if yto is not None and conflicts("M3",(x-50,min(y,yto)-50,x+50,max(y,yto)+50),net): return False
    return True
def pick_y(net,x,ylo,yhi,yt,xa=None):
    ys=sorted([ylo,yhi]+list(range(ylo+200,yhi-199,50)),key=lambda y:abs(y-yt))     # pad flush with the pin end, or clear of it
    for y in ys:
        if ylo<=y<=yhi and stack_ok(x,y,net,xa,yt): return y
    ERR.append(("PICK",(x,ylo,x,yhi),net,[])); return ys[0]
def free_m3(net,xlo,xhi,ya,yb,prefer=None,step=50):
    prefer=(xlo+xhi)//2 if prefer is None else prefer
    for x in sorted(range(xlo,xhi+1,step),key=lambda x:abs(x-prefer)):
        if not conflicts("M3",(x-90,min(ya,yb)-90,x+90,max(ya,yb)+90),net): return x
    ERR.append(("FREE",(xlo,ya,xhi,yb),net,[])); return prefer
def chan(net,ch,i,ends,ext=None):
    """ends: list of (x, descriptor); M2 on track i of channel ch joining M3 drops at each x"""
    yt=track(ch,i); xs_=[]
    for x,e in ends:
        k=e[0]
        if k=="st":   y=pick_y(net,x,e[1]+190,e[2]-190,yt); stack(x,y,net); m3(x,y,yt,net)
        elif k=="st1": stack(x,e[1],net,m1pad=(len(e)<3)); m3(x,e[1],yt,net)
        elif k=="st2": y=pick_y(net,x,e[2]+190,e[3]-190,yt,xa=e[1]); stack(x,y,net,xa=e[1]); m3(x,y,yt,net)
        elif k=="v2":  via2(x,e[1],net,m2pad=False); m3(x,e[1],yt,net)
        elif k=="m3":  add("M3",(x-50,min(yt-50,e[1]),x+50,max(yt+50,e[1])),net)
        elif k=="none": pass
        if k!="m2": via2(x,yt,net)
        xs_.append(x)
    if ext: xs_+=list(ext)
    m2(yt,min(xs_),max(xs_),net); return yt
def row_track(net,row,which=0):
    y0=Y[row]; c=sorted(set((r[1]+r[3])//2 for r in OB["M2"] if r[4]==net and r[0]<=0 and r[2]>=5000 and y0<=r[1]<=y0+33000))
    return c[which]
def pin_x(net,row):
    y0=Y[row]; c=[r for r in OB["M1"] if r[4]==net and y0<=r[1]<=y0+H and r[3]-r[1]>=6000]
    return (c[0][0]+c[0][2])//2
# ================================================================ datapath, per bit
MUXS=(Y["MUX"]+450,Y["MUX"]+1610)
def rng(row): return (Y[row]+1050,Y[row]+7600)
XSH={}
def bit(b):
    x0=xs(b); n=lambda p:"%s%d"%(p,b)
    # acc1: ACC1 Q -> shifter in
    chan(n("acc1_"),"c3",0,[(x0+6905,("st",)+rng("ACC1")),(x0+3260,("v2",Y["SH"]+25790))])
    # bus: TDRV OUT, bus latch D, memory iobus
    xm=MEM_X+15040+2100*b; yt=track("c6",b); yv=MEM_Y-500
    chan(n("bus"),"c6",b,[(x0+6905,("st",)+rng("TDRV")),(x0+400,("st",)+rng("BUSL")),(xm,("v2",yv))])
    add("M2",(xm-100,yv-150,xm+100,yv+150),n("bus")); add("M2",(xm-50,yv,xm+50,MEM_Y+300),n("bus"))
    LABELS.append(("bus<%d>"%b,"M2",MEM_X-1500,yt))
    # acc: ACC2 Q -> TDRV IN, ACC1 D
    chan(n("acc"),"c5",0,[(x0+6905,("st",)+rng("ACC2")),(x0+3730,("st1",Y["TDRV"]+5200))])
    chan(n("acc"),"c4",0,[(x0+6905,("st",)+rng("ACC2")),(x0+400,("st",)+rng("ACC1"))])
    # sh: shifter out -> trunk -> mux C, adder A (M3 strip)
    st=sorted(r[:4] for r in OB["M3"] if r[4]==n("sh") and r[2]-r[0]>2000)[0]; ys=(st[1]+st[3])//2
    y2=track("c2",8)
    X=free_m3(n("sh"),st[0]+140,st[2]-140,y2,Y8,prefer=x0+3600); XSH[b]=X
    chan(n("sh"),"c2",8,[(x0+1290,("st",Y["SH"]+1250,Y["SH"]+8050)),(X,("m3",Y8+50))])
    via3(X,Y8,n("sh")); m4v(X,Y8,ys,n("sh")); via3(X,ys,n("sh"),m3pad=False)       # M4 over the adder to the A strip
    if X==x0+3600:
        y=pick_y(n("sh"),X,MUXS[0]+190,MUXS[1]-190,MUXS[0]); via1(X,y,n("sh")); via2(X,y,n("sh"),m2pad=False); add("M2",(X-100,y-150,X+100,y+150),n("sh"))
    else: chan(n("sh"),"c7",1,[(X,("none",)),(x0+3600,("st",)+MUXS)])
    # sum: adder S -> mux A
    s=sorted((r[:4] for r in OB["M1"] if r[4]==n("sum") and r[1]>Y["ADD"] and r[3]-r[1]>5000))[0]; sx=(s[0]+s[2])//2
    if abs(sx-(x0+800))<=150:
        X=x0+800; ya=pick_y(n("sum"),X,MUXS[0]+190,MUXS[1]-190,MUXS[1]); yb=pick_y(n("sum"),X,s[1]+700,s[1]+2500,s[1],xa=sx)
        stack(X,ya,n("sum")); stack(X,yb,n("sum"),xa=sx); m3(X,ya,yb,n("sum"))
    else: chan(n("sum"),"c8",0,[(sx,("st",s[1]+500,s[1]+2500)),(x0+800,("st",)+MUXS)])
    # bl: bus latch Q -> mux B, adder B (M1 pad)
    bp=[r[:4] for r in OB["M1"] if r[4]==n("bl") and r[1]>Y["ADD"]]; bx0=min(r[0] for r in bp); bx1=max(r[2] for r in bp); by=(bp[0][1]+bp[0][3])//2
    xb=max(bx0+90,min(bx1-130,(bx0+bx1)//2+20)); xb-=xb%5
    xt=xb if b<7 else x0+1500; yp=by+500; N=n("bl")
    chan(N,"c7",0,[(x0+6905,("st",)+rng("BUSL")),(x0+2200,("st",)+MUXS),(xt,("m3",Y8+50))])
    via3(xt,Y8,N)                                              # M4 over the adder (its M3 is full of horizontal wires)
    if xt!=xb: add("M4",(min(xt,xb)-50,Y8-50,max(xt,xb)+50,Y8+50),N)
    m4v(xb,Y8,yp,N); via3(xb,yp,N,m3pad=False); add("M3",(xb-100,yp-150,xb+100,yp+150),N); via2(xb,yp,N,m2pad=False,m3pad=False)
    add("M2",(xb-90,by-90,xb+90,yp+90),N); via1(xb,by,N,m1pad=False)
    # mo: mux Y -> ACC2 D
    Xm=free_m3(n("mo"),x0+4400,x0+6300,track("c7",2),track("c5",2),prefer=x0+5000)
    chan(n("mo"),"c7",2,[(x0+6905,("st",)+rng("MUX")),(Xm,("m3",track("c5",2)))])
    chan(n("mo"),"c5",2,[(Xm,("none",)),(x0+400,("st",)+rng("ACC2"))])
for b in bits: bit(b)
# ================================================================ control
LTN=["ck1","ckb1","ck2","ckb2","en","enb","l_sa2","l_sa1","l_sa0","l_madd","l_mmem","l_msh","l_sub"]
RTN=["mem_read","mem_write","ck1","ck2","instr3","instr4","instr5"]
ltx=lambda n:LT(LTN.index(n)); rtx=lambda n:RT(RTN.index(n))
TR=collections.defaultdict(list)       # trunk (side,net) -> ys
def lsink(net,y): m2(y,ltx(net),60,net); TR[("L",net)].append(y)
def rsink(net,y,xto): m2(y,rtx(net),xto,net); TR[("R",net)].append(y)
# clock buffers -> c1 tracks -> left trunks (ck1, ck2 also to right trunks for the memory)
for i,(slot,pin,net) in enumerate(((0,1305,"ckb1"),(0,4105,"ck1"),(1,1305,"ckb2"),(1,4105,"ck2"),(2,1305,"enb"),(2,4105,"en"))):
    ext=[ltx(net)]+([rtx(net)] if net in RTN else [])
    yt=chan(net,"c1",i,[(slot*W+pin,("st",)+rng("AUX"))],ext=ext); TR[("L",net)].append(yt)
    if net in RTN: TR[("R",net)].append(yt)
for row in ("CTL","ACC1","BUSL"): lsink("ck1",row_track("ck1",row)); lsink("ckb1",row_track("ckb1",row))
lsink("ck2",row_track("ck2","ACC2")); lsink("ckb2",row_track("ckb2","ACC2"))
lsink("en",row_track("en","TDRV")); lsink("enb",row_track("enb","TDRV"))
# control latch Q -> c2 tracks -> left trunks -> sinks
for i,sg in enumerate(CTLSIG):
    if sg=="byp": continue
    net="l_"+sg; yt=chan(net,"c2",i,[(i*W+6905,("st",)+rng("CTL"))],ext=[ltx(net)]); TR[("L",net)].append(yt)
for sg in ("sa2","sa1","sa0"): lsink("l_"+sg,row_track("l_"+sg,"SH"))
for sg in ("madd","mmem","msh"): lsink("l_"+sg,row_track("l_"+sg,"MUX"))
sp_=sorted(r[:4] for r in OB["M2"] if r[4]=="l_sub")[0]; ysub=(sp_[1]+sp_[3])//2
xsub=(sp_[0]+sp_[2])//2; add("M4",(ltx("l_sub")-50,ysub-50,xsub+50,ysub+50),"l_sub"); via3(xsub,ysub,"l_sub",m3pad=False)
m3(ltx("l_sub"),track("c2",0),ysub,"l_sub"); via3(ltx("l_sub"),ysub,"l_sub")
# PLA outputs -> c1 tracks -> control latch D
for i,sg in enumerate(CTLSIG):
    net="p_"+sg; chan(net,"c1",6+i,[(pin_x(net,"PLA"),("st",)+rng("PLA")),(i*W+400,("st",)+rng("CTL"))])
# drv_enable -> enable buffer
chan("drv_enable","c0",0,[(pin_x("drv_enable","PLA"),("st",)+rng("PLA")),(2*W+930,("st1",Y["AUX"]+5200))])
# mem_read / mem_write / address -> right trunks -> memory
def mem_pin(net):
    r=sorted(r[:4] for r in OB["M2"] if r[4]==net and r[0]==MEM_X)[0]; return (r[1]+r[3])//2
for i,net in enumerate(("mem_write","mem_read")):
    yt=chan(net,"c0",1+i,[(pin_x(net,"PLA"),("st",)+rng("PLA"))],ext=[rtx(net)]); TR[("R",net)].append(yt)
for k in (3,4,5):
    net="instr%d"%k; yt=chan(net,"c0",k,[(2800*k+630,("st1",5200))],ext=[rtx(net)]); TR[("R",net)].append(yt)
for net in RTN: rsink(net,mem_pin(net),MEM_X+300)
for (side,net),ys in TR.items():
    x=ltx(net) if side=="L" else rtx(net); m3(x,min(ys),max(ys),net)
    for y in ys: via2(x,y,net)
# ================================================================ power
VS=(79800,80800); GS=(81600,82600); RAILS=[]
def rail(net,ya,yb,xfrom): RAILS.append((net,ya,yb,xfrom))
for row,xe in (("PLA",68600),("AUX",3*W),("CTL",DW),("ACC1",DW),("ACC2",DW),("TDRV",DW),("BUSL",DW),("MUX",DW)):
    rail("GND",Y[row],Y[row]+300,xe); rail("VDD",Y[row]+H-300,Y[row]+H,xe)
s=Y["SH"]; rail("GND",s,s+300,DW); rail("VDD",s+10595,s+11195,DW); rail("GND",s+21490,s+22090,DW); rail("VDD",s+32385,s+32685,DW)
for net in ("VDD","GND"):
    r=sorted(set((r[1],r[3]) for r in OB["M1"] if r[4]==net and r[1]>Y["ADD"] and r[2]-r[0]>1500 and r[2]<=DW))[0]; rail(net,r[0],r[1],78030)
YB=-65; YT=max(r[2] for r in RAILS)+65
for net,(xa,xb) in (("VDD",VS),("GND",GS)):
    add("M3",(xa,YB,xb,YT),net); LABELS.append((net,"M3",(xa+xb)//2,(YB+YT)//2))
    for nn,ya,yb,xf in RAILS:
        if nn!=net: continue
        yc=(ya+yb)//2
        if conflicts("M1",(xf-200,ya,xb,yb),net):            # blocked on M1 (shifter side strap): bridge on M2
            add("M2",(xf-900,yc-90,xb,yc+90),net)
            for dx in (300,600): add("VIA1",sq(xf-dx,yc,50),net)
        else:
            add("M1",(xf-200,ya,xb,yb),net); add("M2",(xa,yc-90,xb,yc+90),net)
            for dx in (200,500,800): add("VIA1",sq(xa+dx,yc,50),net)
        for dx in (125,375,625,875): add("VIA2",sq(xa+dx,yc,50),net)                  # wide metal: 4 vias, spacing 0.15
# memory power: extend its M4 straps down, M4 across to the core straps
for net,(xa,xb),yv in (("VDD",VS,MEM_Y-1500),("GND",GS,MEM_Y-2500)):
    r=sorted(r[:4] for r in OB["M4"] if r[4]==net and r[3]-r[1]>20000)[0]
    add("M4",(r[0],yv,r[2],MEM_Y+200),net); add("M4",(xa,yv,r[2],yv+400),net)
    for dx in (125,375,625,875): add("VIA3",sq(xa+dx,yv+200,50),net)
# ================================================================ core pin labels
for k in range(6): LABELS.append(("instr<%d>"%k,"M1",2800*k+630,5200))
LABELS+=[("phi1","M1",930,Y["AUX"]+5200),("phi2","M1",W+930,Y["AUX"]+5200)]
for nm,net in (("loadbus","loadbus"),("storebus","storebus")): LABELS.append((nm,"M1",pin_x(net,"PLA"),4300))
o=sorted(r[:4] for r in OB["M1"] if r[4]=="overflow")[0]; LABELS.append(("overflow","M1",(o[0]+o[2])//2,(o[1]+o[3])//2))
if __name__=="__main__":
    print("shapes:",{k:len(v) for k,v in RTS.items()}," sh trunks:",{b:XSH[b]-xs(b) for b in bits})
    print("ERR",len(ERR))
    for e in ERR[:40]: print("  ",e)
