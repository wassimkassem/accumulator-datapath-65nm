#!/usr/bin/env python3
"""usage: post.py <name> <period_ns> [csv]  -> checks the run against the behavioural model, timing and power numbers"""
import sys,glob,bisect
from prog import *
name=sys.argv[1]; T=float(sys.argv[2])*1e-9; V=1.2
def psf(fn):
    d={}; inv=False
    for ln in open(fn,errors="replace"):
        if ln.startswith("VALUE"): inv=True; continue
        if not inv: continue
        if ln.startswith("END"): break
        p=ln.split()
        if len(p)==2 and p[0].startswith('"'):
            try: d.setdefault(p[0].strip('"'),[]).append(float(p[1]))
            except ValueError: pass
    return d
fn=(glob.glob(name+".raw/tran.tran*") or [None])[0]
if not fn: print(name,"NO OUTPUT"); sys.exit(1)
d=psf(fn); t=d["time"]
def at(s,tt):
    k=min(max(bisect.bisect_left(t,tt),1),len(t)-1); y=d[s]
    return y[k-1]+(y[k]-y[k-1])*(tt-t[k-1])/max(t[k]-t[k-1],1e-18)
def word(p,tt):
    v=0
    for k in range(8):
        x=at("%s%d"%(p,k),tt)
        if x>0.75*V: v|=1<<k
        elif x>0.25*V: return None
    return v
def last_cross(sigs,t0,t1):
    """last time any signal crosses VDD/2 inside [t0,t1]"""
    a=bisect.bisect_left(t,t0); b=bisect.bisect_right(t,t1); last=None
    for s in sigs:
        y=d[s]
        for k in range(b-1,a,-1):
            if (y[k-1]-0.6)*(y[k]-0.6)<0: 
                tc=t[k-1]+(t[k]-t[k-1])*(0.6-y[k-1])/(y[k]-y[k-1]); last=tc if last is None or tc>last else last; break
    return last
def avg_i(t0,t1):
    a=bisect.bisect_left(t,t0); b=bisect.bisect_right(t,t1); q=0.0; y=d["Vdd:p"]
    for k in range(a+1,b): q+=-(y[k]+y[k-1])/2*(t[k]-t[k-1])
    return q/max(t[b-1]-t[a],1e-18)
exp=model(); ok=True; rows=[]; g=lambda p:["%s%d"%(p,k) for k in range(8)]
h=lambda v:"--" if v is None else "%02X"%v
for n,((op,f,dd),(eacc,ebus,eov)) in enumerate(zip(PROG,exp)):
    t0=n*T; acc=word("acc",t0+0.995*T); bus=word("bus_",t0+0.44*T); ov=1 if at("overflow",t0+0.90*T)>0.6 else 0
    good=(eacc is None or acc==eacc) and (ebus is None or bus==ebus) and (eov is None or ov==eov)
    if op=="LOAD": good&=at("loadbus",t0+0.4*T)>0.9*V
    if op=="STORE": good&=at("storebus",t0+0.4*T)>0.9*V
    ok&=good; tr=t0+P1[0]*T+TR/2
    tm=last_cross(g("mo"),tr,t0+T); p=avg_i(t0,t0+T)*V
    rows.append((n,op,f,h(dd),h(eacc),h(acc),h(ebus),h(bus) if ebus is not None else "--",eov if eov is not None else "-",ov,"ok" if good else "FAIL",(tm-tr)*1e12 if tm else 0.0,p*1e6))
print("=== %s  T = %.3g ns (%.0f MHz): %s   average power %.1f uW  (avg I %.1f uA)"%(name,T*1e9,1e-6/T,"PASS" if ok else "FAIL",avg_i(2*T,len(PROG)*T)*V*1e6,avg_i(2*T,len(PROG)*T)*1e6))
if len(sys.argv)>3:
    print(" cyc op    f data | acc exp/got | bus exp/got | ovf exp/got | chk | mux-out settle after phi1 (ps) | P (uW)")
    for r in rows: print(" %3d %-5s %d  %s  |  %s / %s   |  %s / %s   |   %s / %s    | %-4s| %8.1f | %8.1f"%r)
    # worst cycle breakdown
    w=max(rows,key=lambda r:r[11]); n=w[0]; t0=n*T; tr=t0+P1[0]*T+TR/2
    print(" critical cycle: %d (%s %d); stage completion times after the phi1 edge (ps):"%(n,w[1],w[2]))
    for lab,s in (("ck1 (clock buffer)",["ck1"]),("bus (memory read)",g("bus_")),("bl (bus latch)",g("bl")),("acc1 (ACC1 latch)",g("acc1_")),("sh (shifter)",g("sh")),("sum (adder)",g("sum")),("mo (mux out, ACC2 D)",g("mo"))):
        tc=last_cross(s,tr-0.02*T,t0+(P1[1]-0.01)*T if lab[:2] in ("ck","bu","bl","ac") else t0+T); print("   %-24s %s"%(lab,"%.1f"%((tc-tr)*1e12) if tc else "no transition"))
    t2=t0+P2[0]*T+TR/2; tc=last_cross(g("acc"),t2,t0+T); print("   %-24s %s (after the phi2 edge)"%("acc (ACC2 latch)","%.1f"%((tc-t2)*1e12) if tc else "no transition"))
    # per-opcode power
    byop={}
    for r in rows[2:]: byop.setdefault(r[1],[]).append(r[12])
    print(" power per instruction (uW): "+"  ".join("%s avg %.0f max %.0f"%(k,sum(v)/len(v),max(v)) for k,v in byop.items()))
    wr=max(rows[2:],key=lambda r:r[12]); print(" worst-case cycle power: %.1f uW in cycle %d (%s %d, acc %s)"%(wr[12],wr[0],wr[1],wr[2],wr[5]))
    sig=["phi1","phi2","ck1","ck2","overflow","loadbus","storebus","mem_read","mem_write","drv_enable"]+g("bus_")+g("acc")+g("mo")+g("sum")+["instr_%d"%k for k in range(6)]+["Vdd:p"]
    step=max(1,len(t)//6000)
    with open(sys.argv[3],"w") as f:
        f.write("time,"+",".join(sig)+"\n")
        for k in range(0,len(t),step): f.write("%.5e,"%t[k]+",".join("%.4g"%d[s][k] for s in sig)+"\n")
