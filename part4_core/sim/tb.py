#!/usr/bin/env python3
"""usage: tb.py <period_ns> <name>  -> <name>.scs  (Spectre test bench for the extracted core)"""
import sys,os
from prog import *
MODEL=os.environ.get("SPECTRE_MODEL65","crn65gplus_2d5_lk_v1d0.scs")   # Spectre model file of the kit (not distributed)
T=float(sys.argv[1])*1e-9; name=sys.argv[2]; N=len(PROG); V=1.2
L=["// %s.scs: extracted core, period %.3g ns, %d instructions"%(name,T*1e9,N),"simulator lang=spectre",'include "%s" section=tt'%MODEL,'include "core_pex.scs"',
   "Vdd (vdd 0) vsource dc=%g"%V]
def pwl(node,vals,t_of):
    """vals: one logic value per cycle; value of cycle n applied from t_of(n)"""
    w=[0,vals[0]*V]; cur=vals[0]
    for n in range(1,N):
        if vals[n]!=cur: t=t_of(n); w+=[t,cur*V,t+TR,vals[n]*V]; cur=vals[n]
    L.append("V%s (%s 0) vsource type=pwl wave=[%s]"%(node,node," ".join("%.6g"%x for x in w)))
for ph,(a,b) in (("phi1",P1),("phi2",P2)):
    L.append("V%s (%s 0) vsource type=pulse val0=0 val1=%g period=%.6g delay=%.6g rise=%g fall=%g width=%.6g"%(ph,ph,V,T,a*T,TR,TR,(b-a)*T-TR))
ti=lambda n:(n+TI)*T
for k in range(3): pwl("instr_%d"%k,[(OPC[op]>>(2-k))&1 for op,f,d in PROG],ti)
for k in range(3): pwl("instr_%d"%(3+k),[(f>>(2-k))&1 for op,f,d in PROG],ti)
# external bus driver: active only in LOAD cycles (what the outside world does when loadbus is high)
pwl("ld",[1 if op=="LOAD" else 0 for op,f,d in PROG],lambda n:(n+TI)*T+0.04*T)
for k in range(8):
    pwl("xd%d"%k,[((d or 0)>>k)&1 for op,f,d in PROG],ti)
    L.append("S%d (bus_%d xd%d ld 0) relay vt1=0.4 vt2=0.8 ropen=1T rclosed=200"%(k,k,k))
    L.append("Cb%d (bus_%d 0) capacitor c=10f"%(k,k))
for o in ("overflow","loadbus","storebus"): L.append("Co%s (%s 0) capacitor c=5f"%(o,o))
grp=lambda p:" ".join("%s%d"%(p,k) for k in range(8))
L+=["simOpts options temp=27 tnom=27 reltol=1e-3 gmin=1e-12 rawfmt=psfascii save=selected",
    "tran tran stop=%.6g maxstep=%.4g errpreset=moderate"%(N*T,T/400),
    "save phi1 phi2 ck1 ck2 instr_0 instr_1 instr_2 instr_3 instr_4 instr_5 overflow loadbus storebus mem_read mem_write drv_enable en l_sub l_madd l_mmem l_msh l_sa2 l_sa1 l_sa0 "
    +" ".join(grp(p) for p in ("bus_","acc","acc1_","bl","sh","sum","mo"))+" Vdd:p"]
open(name+".scs","w").write("\n".join(L)+"\n")
