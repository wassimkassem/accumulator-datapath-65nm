import os
import gdstk, collections
LM={}
# layer map of the kit (not distributed): lines of <name> <purpose> <gds layer> <datatype>
for ln in open(os.environ.get("LAYERMAP65","layermap65.txt")):
    t=ln.split()
    if len(t)==4 and not ln.startswith("#"): LM[(int(t[2]),int(t[3]))]=(t[0],t[1])
MET=("M1","M2","M3","M4","VIA1","VIA2","VIA3")
def rects_of(pts):
    """decompose a rectilinear polygon (list of (x,y) ints) into rectangles"""
    n=len(pts)
    xs=sorted(set(p[0] for p in pts)); ys=sorted(set(p[1] for p in pts))
    if n==4 and len(xs)==2 and len(ys)==2: return [(xs[0],ys[0],xs[1],ys[1])]
    out=[]
    for ya,yb in zip(ys[:-1],ys[1:]):
        ym=(ya+yb)/2.0; xc=[]
        for i in range(n):
            (x0,y0),(x1,y1)=pts[i],pts[(i+1)%n]
            if x0==x1 and min(y0,y1)<ym<max(y0,y1): xc.append(x0)
        xc.sort()
        for a,b in zip(xc[0::2],xc[1::2]):
            if b>a: out.append((a,ya,b,yb))
    return out
def load(gds,top):
    """returns shapes {layer:[rect,...]} for drawing+pin purposes of metal/via layers, labels [(text,layer,x,y)], bbox"""
    lib=gdstk.read_gds(gds); c=[c for c in lib.cells if c.name==top][0]
    labels=[(l.text,LM.get((l.layer,l.texttype),("?","?"))[0],round(l.origin[0]*1e3),round(l.origin[1]*1e3)) for l in c.labels]
    c.flatten(); S=collections.defaultdict(list); bb=None
    polys=list(c.polygons)
    for p in c.paths: polys+=p.to_polygons()
    for p in polys:
        lay,pur=LM.get((p.layer,p.datatype),("?","?"))
        pts=[(round(x*1e3),round(y*1e3)) for x,y in p.points]
        b=(min(q[0] for q in pts),min(q[1] for q in pts),max(q[0] for q in pts),max(q[1] for q in pts))
        bb=b if bb is None else (min(bb[0],b[0]),min(bb[1],b[1]),max(bb[2],b[2]),max(bb[3],b[3]))
        if lay in MET and pur in("drawing","pin"):
            for r in rects_of(pts): S[lay].append(r)
    for k in S: S[k]=sorted(set(S[k]))
    return S,labels,bb
def touch(a,b):
    dx=min(a[2],b[2])-max(a[0],b[0]); dy=min(a[3],b[3])-max(a[1],b[1])
    return dx>=0 and dy>=0 and (dx>0 or dy>0)
def over(a,b): return min(a[2],b[2])-max(a[0],b[0])>0 and min(a[3],b[3])-max(a[1],b[1])>0
UP={"M1":("VIA1","M2"),"M2":("VIA2","M3"),"M3":("VIA3","M4")}; DN={"M2":("VIA1","M1"),"M3":("VIA2","M2"),"M4":("VIA3","M3")}
def flood(S,layer,pt):
    """net = set of (layer,rect) electrically connected (through metal and vias) to the shape of `layer` containing pt"""
    seed=[r for r in S[layer] if r[0]<=pt[0]<=r[2] and r[1]<=pt[1]<=r[3]]
    seen=set((layer,r) for r in seed); st=list(seen)
    while st:
        lay,r=st.pop()
        for q in S[lay]:
            if (lay,q) not in seen and touch(r,q): seen.add((lay,q)); st.append((lay,q))
        for tbl in (UP,DN):
            if lay in tbl:
                v,ol=tbl[lay]
                for vr in S.get(v,[]):
                    if over(r,vr):
                        for q in S.get(ol,[]):
                            if (ol,q) not in seen and over(q,vr): seen.add((ol,q)); st.append((ol,q))
    return seen
