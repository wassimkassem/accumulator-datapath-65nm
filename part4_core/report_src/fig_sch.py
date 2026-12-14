import numpy as np, matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
from matplotlib.patches import Polygon, Circle, Arc
plt.rcParams.update({"font.family":"serif","font.size":7,"mathtext.fontset":"dejavuserif"})
LW=0.7
def L(ax,*pts,**k): 
    p=np.array(pts); ax.plot(p[:,0],p[:,1],color=k.get("c","k"),lw=k.get("lw",LW),solid_capstyle="round",zorder=2)
def dot(ax,x,y): ax.add_patch(Circle((x,y),0.045,fc="k",ec="k",zorder=3))
def T(ax,x,y,s,**k): ax.text(x,y,s,ha=k.pop("ha","center"),va=k.pop("va","center"),fontsize=k.pop("fs",6.5),**k)
def inv(ax,x,y,lab=None,s=0.55):
    """input at (x,y), output at (x+s+0.12,y)"""
    ax.add_patch(Polygon([(x,y-s/2),(x,y+s/2),(x+s*0.9,y)],fc="white",ec="k",lw=LW,zorder=3)); ax.add_patch(Circle((x+s*0.9+0.06,y),0.06,fc="white",ec="k",lw=LW,zorder=3))
    if lab: T(ax,x+s*0.4,y-s/2-0.16,lab,fs=5.6)
    return x+s*0.9+0.12
def mos(ax,x,y,p=False,lab=None,flip=False,side="r"):
    """vertical channel at x, centre y; gate terminal at (x-0.45,y) (or +0.45 if flip); drain top (x,y+0.35), source bottom (x,y-0.35)"""
    d=-1 if not flip else 1
    L(ax,(x,y+0.35),(x,y+0.18),(x+d*0.14,y+0.18),(x+d*0.14,y-0.18),(x,y-0.18),(x,y-0.35))
    L(ax,(x+d*0.2,y+0.18),(x+d*0.2,y-0.18))
    if p: ax.add_patch(Circle((x+d*0.26,y),0.055,fc="white",ec="k",lw=LW,zorder=3)); L(ax,(x+d*0.315,y),(x+d*0.45,y))
    else: L(ax,(x+d*0.2,y),(x+d*0.45,y))
    if lab: T(ax,x-d*0.08,y,lab,ha="left" if d<0 else "right",fs=5.6)
def hmos(ax,x,y,p=False,lab=None,up=True):
    """pass device: horizontal channel centred (x,y), terminals (x-0.35,y),(x+0.35,y); gate at (x,y+0.45) if up else (x,y-0.45)"""
    d=1 if up else -1
    L(ax,(x-0.35,y),(x-0.18,y),(x-0.18,y+d*0.14),(x+0.18,y+d*0.14),(x+0.18,y),(x+0.35,y)); L(ax,(x-0.18,y+d*0.2),(x+0.18,y+d*0.2))
    if p: ax.add_patch(Circle((x,y+d*0.26),0.055,fc="white",ec="k",lw=LW,zorder=3)); L(ax,(x,y+d*0.315),(x,y+d*0.45))
    else: L(ax,(x,y+d*0.2),(x,y+d*0.45))
    if lab: T(ax,x+0.22,y+d*0.33,lab,ha="left",fs=5.6)
def vdd(ax,x,y): L(ax,(x,y),(x,y+0.12)); L(ax,(x-0.14,y+0.12),(x+0.14,y+0.12)); 
def gnd(ax,x,y): L(ax,(x,y),(x,y-0.1)); L(ax,(x-0.14,y-0.1),(x+0.14,y-0.1)); L(ax,(x-0.08,y-0.15),(x+0.08,y-0.15))
def fin(ax,fig,name,xl,yl):
    ax.set_xlim(*xl); ax.set_ylim(*yl); ax.set_aspect("equal"); ax.axis("off"); fig.savefig("figs/%s.pdf"%name,bbox_inches="tight",pad_inches=0.02); plt.close(fig)
# ---------------- latch
fig,ax=plt.subplots(figsize=(3.45,1.75))
T(ax,-0.15,1,"D",ha="right"); L(ax,(-0.1,1),(0.45,1))
hmos(ax,0.8,1,lab="0.4",up=True); hmos(ax,0.8,1,p=True,up=False); T(ax,0.8,1.6,"CLK"); T(ax,0.8,0.38,"$\\overline{\\mathrm{CLK}}$"); T(ax,0.52,0.6,"0.6",ha="right",fs=5.6)
L(ax,(1.15,1),(1.9,1)); dot(ax,1.5,1); T(ax,1.5,1.15,"X",fs=6)
o=inv(ax,1.9,1,"0.8 / 0.4"); L(ax,(o,1),(3.1,1)); dot(ax,2.75,1); T(ax,2.75,1.15,"$\\overline{\\mathrm{Q}}$",fs=6)
o2=inv(ax,3.1,1,"1.2 / 0.6"); L(ax,(o2,1),(4.15,1)); T(ax,4.2,1,"Q",ha="left")
# feedback inverter (right to left) and feedback TG
L(ax,(2.75,1),(2.75,-0.55),(2.62,-0.55))
ax.add_patch(Polygon([(2.62,-0.55-0.22),(2.62,-0.55+0.22),(2.62-0.4,-0.55)],fc="white",ec="k",lw=LW,zorder=3)); ax.add_patch(Circle((2.16,-0.55),0.06,fc="white",ec="k",lw=LW,zorder=3)); T(ax,2.42,-0.95,"0.3 / 0.2",fs=5.6)
L(ax,(2.1,-0.55),(1.95,-0.55)); hmos(ax,1.6,-0.55,up=True); hmos(ax,1.6,-0.55,p=True,up=False); T(ax,1.6,0.03,"$\\overline{\\mathrm{CLK}}$",fs=6); T(ax,1.6,-1.17,"CLK",fs=6); T(ax,0.92,-0.55,"0.3 / 0.2",fs=5.6,ha="right")
L(ax,(1.25,-0.55),(0.95,-0.55),(0.95,-0.1),(1.5,-0.1),(1.5,1)) if False else L(ax,(1.25,-0.55),(1.05,-0.55),(1.05,0.25),(1.5,0.25),(1.5,1))
T(ax,3.3,-0.55,"widths in $\\mu$m (p / n), $L$ = 60 nm",fs=5.6,ha="left")
fin(ax,fig,"sch_latch",(-0.5,4.5),(-1.35,1.8))
# ---------------- mux3
fig,ax=plt.subplots(figsize=(3.45,1.9))
for i,(n,s) in enumerate((("A (adder)","S0"),("B (memory)","S1"),("C (shifter)","S2"))):
    y=2.0-i*0.95; T(ax,-0.1,y,n,ha="right"); L(ax,(-0.05,y),(0.45,y)); hmos(ax,0.8,y,lab="0.6",up=True); T(ax,0.8,y+0.58,s,fs=6); L(ax,(1.15,y),(1.6,y))
L(ax,(1.6,2.0),(1.6,0.1)); dot(ax,1.6,1.05); L(ax,(1.6,1.05),(2.5,1.05)); T(ax,1.75,1.2,"Z",fs=6)
o=inv(ax,2.5,1.05,"0.4 / 0.6"); L(ax,(o,1.05),(3.6,1.05)); dot(ax,3.3,1.05); T(ax,3.3,0.8,"$\\overline{\\mathrm{Z}}$",fs=6)
o2=inv(ax,3.6,1.05,"1.2 / 0.6"); L(ax,(o2,1.05),(4.6,1.05)); T(ax,4.65,1.05,"Y",ha="left")
# keeper
mos(ax,2.1,1.9,p=True,flip=True); vdd(ax,2.1,2.25); L(ax,(2.1,1.55),(2.1,1.05)); dot(ax,2.1,1.05); L(ax,(2.55,1.9),(3.3,1.9),(3.3,1.05)); T(ax,2.7,2.25,"keeper pMOS, $W/L$ = 0.15 / 0.12",ha="left",fs=5.4)
fin(ax,fig,"sch_mux3",(-1.5,4.9),(-0.2,2.75))
# ---------------- tristate driver
def gate(ax,x,y,kind):
    """2-input gate body; inputs at (x,y+0.15),(x,y-0.15); output (x+0.82,y)"""
    if kind=="nand":
        L(ax,(x+0.35,y+0.3),(x,y+0.3),(x,y-0.3),(x+0.35,y-0.3)); ax.add_patch(Arc((x+0.35,y),0.6,0.6,theta1=-90,theta2=90,lw=LW,color="k",zorder=3))
    else:
        t=np.linspace(-1,1,30); ax.plot(x+0.12*(1-t**2),y+0.3*t,color="k",lw=LW); ax.plot(x+0.7*(1-np.abs(t)**1.7),y+0.3*t,color="k",lw=LW)
    ax.add_patch(Circle((x+0.76,y),0.06,fc="white",ec="k",lw=LW,zorder=3)); return x+0.82
fig,ax=plt.subplots(figsize=(3.45,1.85))
T(ax,-0.1,1.25,"IN (acc)",ha="right"); L(ax,(-0.05,1.25),(0.5,1.25)); dot(ax,0.5,1.25); L(ax,(0.5,2.0),(0.5,0.5)); L(ax,(0.5,2.0),(1.2,2.0)); L(ax,(0.5,0.5),(1.25,0.5))
T(ax,-0.1,2.3,"EN",ha="right"); L(ax,(-0.05,2.3),(1.0,2.3),(1.0,2.3)); L(ax,(1.0,2.3),(1.2,2.3))
T(ax,-0.1,0.2,"$\\overline{\\mathrm{EN}}$",ha="right"); L(ax,(-0.05,0.2),(1.25,0.2))
o=gate(ax,1.2,2.15,"nand"); T(ax,1.5,1.72,"p 0.6, n 0.6",fs=5.4); o2=gate(ax,1.2,0.35,"nor"); T(ax,1.5,-0.1,"p 1.2, n 0.3",fs=5.4)
mos(ax,3.2,1.75,p=True,lab="2.4"); mos(ax,3.2,0.75,lab="1.2"); vdd(ax,3.2,2.1); gnd(ax,3.2,0.4); L(ax,(3.2,1.4),(3.2,1.1)); dot(ax,3.2,1.25); L(ax,(3.2,1.25),(4.0,1.25)); T(ax,4.05,1.25,"OUT (bus)",ha="left")
L(ax,(o,2.15),(2.4,2.15),(2.4,1.75),(2.75,1.75)); L(ax,(o2,0.35),(2.4,0.35),(2.4,0.75),(2.75,0.75)); T(ax,2.3,2.3,"PG",fs=5.6); T(ax,2.3,0.2,"NG",fs=5.6)
fin(ax,fig,"sch_tdrv",(-1.1,5.3),(-0.3,2.6))
# ---------------- clock buffer
fig,ax=plt.subplots(figsize=(3.45,0.8))
T(ax,-0.1,0,"IN ($\\phi_1$, $\\phi_2$ or drv_enable)",ha="right"); L(ax,(-0.05,0),(0.5,0)); o=inv(ax,0.5,0,"4.8 / 2.4"); L(ax,(o,0),(2.0,0)); dot(ax,1.6,0); L(ax,(1.6,0),(1.6,0.5),(2.6,0.5)); T(ax,2.65,0.5,"$\\overline{\\mathrm{CK}}$",ha="left")
o=inv(ax,2.0,0,"4.8 / 2.4"); L(ax,(o,0),(3.4,0)); T(ax,3.45,0,"CK",ha="left")
fin(ax,fig,"sch_ckbuf",(-3.2,3.9),(-0.55,0.7))
# ---------------- PLA
TERMS=[("100---",["drv_enable","mem_write"]),("111---",["mux_sh"]),("011---",["mux_mem","mem_read"]),("101---",["mux_add","mem_read","shift_bypass"]),("001---",["mux_sh","mem_write","shift_bypass","load_bus"]),
       ("110---",["subtract","mux_add","mem_read","shift_bypass"]),("-00---",["mux_sh","shift_bypass"]),("010---",["mux_sh","mem_read","shift_bypass","store_bus"]),("1111--",["sa2"]),("111-1-",["sa1"]),("111--1",["sa0"])]
OUTS=["subtract","mux_add","mux_mem","mux_sh","drv_enable","mem_write","mem_read","shift_bypass","load_bus","store_bus","sa2","sa1","sa0"]
NAME=["PUT","SHIFT","GET","ADD","LOAD","SUB","NOP, PUT","STORE","SHIFT, i3","SHIFT, i4","SHIFT, i5"]
fig,ax=plt.subplots(figsize=(7.1,3.0)); dx=0.42; dy=0.36; nt=len(TERMS); xo=6*2*dx+1.2
for k in range(6):
    for j,(pol) in enumerate(("t","c")):
        x=(2*k+j)*dx; L(ax,(x,0.25),(x,-(nt-1)*dy-0.2),c="0.55",lw=0.5); T(ax,x,0.42,("$i_%d$"%k) if j==0 else ("$\\overline{i_%d}$"%k),fs=6)
for r,(cube,outs) in enumerate(TERMS):
    y=-r*dy; L(ax,(-0.75,y),(xo+len(OUTS)*dx,y),c="0.2",lw=0.5); T(ax,-1.2,y,"$P_{%d}$"%r,fs=6,ha="right"); T(ax,-3.6,y,NAME[r],fs=5.8,ha="left")
    ax.add_patch(plt.Rectangle((-1.12,y-0.07),0.36,0.14,fc="white",ec="k",lw=0.6,zorder=3))
    for k,ch in enumerate(cube):
        if ch=="-": continue
        x=(2*k+(1 if ch=="1" else 0))*dx; ax.add_patch(Circle((x,y),0.075,fc="#b22222",ec="none",zorder=4))     # product line is pulled low by the complement of the wanted literal
    for o in outs: ax.add_patch(Circle((xo+OUTS.index(o)*dx,y),0.075,fc="#1f4e9c",ec="none",zorder=4))
for j,o in enumerate(OUTS):
    x=xo+j*dx; L(ax,(x,0.2),(x,-(nt-1)*dy-0.55),c="0.55",lw=0.5); ax.add_patch(plt.Rectangle((x-0.07,0.2),0.14,0.3,fc="white",ec="k",lw=0.6,zorder=3))
    ax.add_patch(Polygon([(x-0.13,-(nt-1)*dy-0.55),(x+0.13,-(nt-1)*dy-0.55),(x,-(nt-1)*dy-0.82)],fc="white",ec="k",lw=0.6,zorder=3)); ax.add_patch(Circle((x,-(nt-1)*dy-0.87),0.045,fc="white",ec="k",lw=0.6,zorder=3))
    T(ax,x,-(nt-1)*dy-1.0,o,fs=6,rotation=60,ha="right",va="top")
T(ax,2.3,0.85,"AND plane (NOR of literals)",fs=6.5); T(ax,xo+2.5,0.85,"OR plane (NOR, then inverter)",fs=6.5)
ax.add_patch(plt.Rectangle((xo+6.2,-0.3),0.36,0.14,fc="white",ec="k",lw=0.6)); T(ax,xo+6.7,-0.23,"pMOS load, gate grounded,\n$W/L$ = 0.15 / 0.45 $\\mu$m",fs=5.8,ha="left")
ax.add_patch(Circle((xo+6.38,-1.0),0.075,fc="#b22222",ec="none")); T(ax,xo+6.7,-1.0,"nMOS to GND, 0.4 $\\mu$m,\ngate on the input column",fs=5.8,ha="left")
ax.add_patch(Circle((xo+6.38,-1.8),0.075,fc="#1f4e9c",ec="none")); T(ax,xo+6.7,-1.8,"nMOS to GND, 0.4 $\\mu$m,\ngate on the product line",fs=5.8,ha="left")
ax.add_patch(Polygon([(xo+6.25,-2.45),(xo+6.51,-2.45),(xo+6.38,-2.72)],fc="white",ec="k",lw=0.6)); T(ax,xo+6.7,-2.6,"output inverter 1.2 / 0.6 $\\mu$m",fs=5.8,ha="left")
fin(ax,fig,"sch_pla",(-3.7,xo+11.5),(-(nt-1)*dy-2.1,1.05))
print("ok")
