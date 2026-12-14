"""Metal connectivity check of the assembled core: union-find over M1..M4 + vias (block shapes + routes).
Every tagged block pin shape and every routed shape must sit in a component that carries exactly one net name."""
import sys, numpy as np, collections
import route as R
shapes=[]   # (layer, rect, net or None, src)
for lay,v in R.OB.items():
    for r in v: shapes.append((lay,r[:4],r[4],"blk"))
for lay,v in R.VB.items():
    for r in v: shapes.append((lay,r,None,"blk"))
for lay,v in R.RTS.items():
    for r,n in v: shapes.append((lay,r,n,"rt"))
par=list(range(len(shapes)))
def find(i):
    while par[i]!=i: par[i]=par[par[i]]; i=par[i]
    return i
def uni(i,j):
    a,b=find(i),find(j)
    if a!=b: par[a]=b
idx=collections.defaultdict(list)
for i,s in enumerate(shapes): idx[s[0]].append(i)
arr={l:np.array([shapes[i][1] for i in v],dtype=np.int64) for l,v in idx.items()}
def link(la,lb,strict):
    A,B=arr.get(la),arr.get(lb)
    if A is None or B is None: return
    ia,ib=idx[la],idx[lb]
    for k in range(len(A)):
        r=A[k]; dx=np.minimum(B[:,2],r[2])-np.maximum(B[:,0],r[0]); dy=np.minimum(B[:,3],r[3])-np.maximum(B[:,1],r[1])
        m=((dx>0)&(dy>0)) if strict else ((dx>=0)&(dy>=0)&((dx>0)|(dy>0)))
        for j in np.nonzero(m)[0]: uni(ia[k],ib[j])
for m in ("M1","M2","M3","M4"): link(m,m,False)
for v,(a,b) in {"VIA1":("M1","M2"),"VIA2":("M2","M3"),"VIA3":("M3","M4")}.items(): link(v,a,True); link(v,b,True)
comp=collections.defaultdict(set); netc=collections.defaultdict(set)
for i,s in enumerate(shapes):
    c=find(i)
    if s[2]: comp[c].add(s[2]); netc[s[2]].add(c)
bad=0
for c,ns in comp.items():
    if len(ns)>1: bad+=1; print("SHORT:",sorted(ns))
# routed shapes touching untagged block metal -> short to an internal net
rtc=set(find(i) for i,s in enumerate(shapes) if s[3]=="rt")
for i,s in enumerate(shapes):
    if s[3]=="blk" and s[2] is None and s[0] in ("M1","M2","M3","M4") and find(i) in rtc:
        bad+=1; print("SHORT to internal block metal:",s[:2],comp[find(i)]); 
        if bad>20: break
for n,cs in sorted(netc.items()):
    if len(cs)>1: bad+=1; print("OPEN:",n,len(cs),"pieces")
print("nets checked:",len(netc)," problems:",bad)
