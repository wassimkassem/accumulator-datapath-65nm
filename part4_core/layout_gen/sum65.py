#!/usr/bin/env python3
# usage: sum65.py <ascii drc db>  -> compact list of violated rules; known cell-level waivers are counted separately
import sys,re
WAIVE=re.compile(r"^(CSR\.R\.1|.*\.DN\.|DOD\.R\.1|DPO\.R\.1|DM\d+\.R\.1|ESD\.WARN\.1|PO\.R\.8)")
L=open(sys.argv[1],errors="replace").read().split("\n"); i=1; real=0; waived=[]
while i<len(L)-1:
    name=L[i].strip()
    if not name: i+=1; continue
    h=L[i+1].split(); cnt=int(h[0]); nt=int(h[2])
    txt=[t.strip() for t in L[i+2:i+2+nt] if t.strip() and not t.startswith("Rule File")]; i+=2+nt; bx=[]
    for _ in range(cnt):
        n=int(L[i].split()[2]); i+=1
        while L[i][:1].isalpha(): i+=1
        pts=[]
        for k in range(n): pts+=[int(float(v)) for v in L[i].split()]; i+=1
        bx.append((min(pts[0::2]),min(pts[1::2]),max(pts[0::2]),max(pts[1::2])))
    if not cnt: continue
    if WAIVE.match(name): waived.append("%s(%d)"%(name,cnt)); continue
    real+=cnt; print("##",name,cnt,bx[:6]); [print("    "+t[:150]) for t in txt[:3]]
print("REAL VIOLATIONS:",real,"| waived cell-level checks:"," ".join(waived) if waived else "none")
