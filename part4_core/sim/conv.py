#!/usr/bin/env python3
"""net.dist (+ .pxi) from Calibre xRC (HSPICE) -> flat Spectre netlist core_pex.scs. usage: conv.py net.dist out.scs"""
import sys,re
def nm(s):
    s=s.lower()
    if s=="gnd": return "0"
    s=re.sub(r"[^a-z0-9_]","_",s).strip("_") if not s.isdigit() else "n"+s
    return s if not s[0].isdigit() else "n"+s
def lines(fn):
    out=[]
    for ln in open(fn,errors="replace"):
        ln=ln.rstrip("\n")
        if ln.startswith("+") and out: out[-1]+=" "+ln[1:]
        else: out.append(ln)
    return out
src=sys.argv[1]; o=open(sys.argv[2],"w"); o.write("// flat Spectre netlist converted from Calibre xRC C-only extraction of core\nsimulator lang=spectre\n")
nm_=0; nc=0; models={}
for ln in lines(src):
    t=ln.split()
    if not t or t[0].startswith("*"): continue
    if t[0][0] in "mM":
        d,g,s,b,mod=t[1:6]; pr=[]; SR=mod.endswith("_sr"); mod={"nchpg_sr":"nch","nchpd_sr":"nch","pchpu_sr":"pch"}.get(mod,mod)   # kit has no SRAM device models: logic models, widths x1.5
        for kv in t[6:]:
            if kv.startswith("$"): continue
            k,v=kv.split("="); pr.append("%s=%s"%(k.lower(),v))
        if SR: pr=[("w=%g"%(float(q[2:])*1.5) if q.startswith("w=") else q) for q in pr]
        o.write("m%d (%s %s %s %s) %s %s\n"%(nm_,nm(d),nm(g),nm(s),nm(b),mod,' '.join(pr))); nm_+=1; models[mod]=models.get(mod,0)+1
    elif t[0].lower()==".subckt": o.write("// pins: "+" ".join(nm(x) for x in t[2:])+"\n")
for ln in lines(src+".CORE.pxi"):
    t=ln.split()
    if t and t[0][0] in "cC": o.write("c%d (%s %s) capacitor c=%s\n"%(nc,nm(t[1]),nm(t[2]),t[3])); nc+=1
o.close(); print("devices:",nm_,models,"caps:",nc)
