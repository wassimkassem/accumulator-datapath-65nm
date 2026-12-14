"""Test program, expected results (behavioural model) and stimulus timing shared by the test bench generator and the checker."""
OPC=dict(NOP=0,LOAD=1,STORE=2,GET=3,PUT=4,ADD=5,SUB=6,SHIFT=7)
PROG=[("NOP",0,None),("NOP",0,None),
 ("LOAD",1,0x35),("LOAD",2,0x0F),("LOAD",3,0xA1),("LOAD",4,0xFF),("LOAD",5,0x01),("LOAD",6,0x7F),("LOAD",7,0x00),
 ("GET",1,None),("PUT",0,None),("STORE",0,None),
 ("ADD",2,None),("SUB",3,None),("SHIFT",3,None),("NOP",0,None),("PUT",0,None),("STORE",0,None),
 ("GET",4,None),("ADD",5,None),("GET",6,None),("ADD",5,None),("PUT",0,None),("STORE",0,None),
 ("SHIFT",1,None),("GET",5,None),("SHIFT",7,None),("SUB",5,None),
 ("GET",4,None),("GET",7,None),("GET",4,None),("GET",7,None),
 ("STORE",1,None),("STORE",3,None),("NOP",0,None)]
def model():
    """returns per cycle: (acc after the cycle or None, bus value expected on STORE or None, overflow expected or None)"""
    acc=None; mem={}; out=[]
    for op,f,d in PROG:
        bus=None; ov=None
        if op=="LOAD": mem[f]=d
        elif op=="STORE": bus=mem[f]
        elif op=="GET": acc=mem[f]
        elif op=="PUT": mem[f]=acc
        elif op in("ADD","SUB"):
            b=mem[f] if op=="ADD" else (~mem[f])&255; cin=0 if op=="ADD" else 1
            c7=((acc&127)+(b&127)+cin)>>7; tot=acc+b+cin; ov=c7^(tot>>8); acc=tot&255
        elif op=="SHIFT": acc=(acc<<f)&255
        out.append((acc,bus,ov))
    return out
# timing as fractions of the period T: phi1 high 0.05..0.45, phi2 high 0.55..0.95, instruction changes at 0.52 of the previous cycle
P1=(0.05,0.45); P2=(0.55,0.95); TI=-0.48; TR=20e-12
