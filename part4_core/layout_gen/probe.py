import gdstk, re
import route as R
from geo import LM
INV={v:k for k,v in LM.items()}
lib=gdstk.read_gds("core.gds"); core=[c for c in lib.cells if c.name=="core"][0]
have=set(l.text for l in core.labels); done=set(); u=1e-3
skip=re.compile(r"^(VDD|GND|bus\d|instr\d)$")
for lay in ("M3","M2"):
    for r,n in R.RTS[lay]:
        if n in done or n in have or skip.match(n): continue
        l,d=INV[(lay,"pin")]; core.add(gdstk.Label(n,((r[0]+r[2])/2*u,(r[1]+r[3])/2*u),layer=l,texttype=d)); done.add(n)
lib.write_gds("core_probe.gds"); print("probe labels:",len(done),sorted(done)[:12])
