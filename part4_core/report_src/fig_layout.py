import gdstk, sys, numpy as np, matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
from matplotlib.collections import PolyCollection
sys.path.insert(0,"../layout_gen")
from geo import LM
class R:
    Y={'PLA': 0, 'AUX': 15095, 'CTL': 32590, 'SH': 48285, 'ACC1': 84175, 'ACC2': 98070, 'TDRV': 112265, 'BUSL': 127960, 'MUX': 142455, 'ADD': 156950}
    MEM_X=88600; MEM_Y=128560; H=10895; DW=78320
plt.rcParams.update({"font.family":"serif","font.size":8})
STY=[("NW","#f2ecd0",0.6),("OD","#3aa655",0.9),("PO","#d62728",0.9),("M1","#1f77b4",0.65),("M2","#9467bd",0.6),("M3","#17a2a2",0.6),("M4","#e69f00",0.65)]
lib=gdstk.read_gds("../layout/core.gds"); c=[c for c in lib.cells if c.name=="core"][0]; c.flatten()
by={}
for p in c.polygons:
    n=LM.get((p.layer,p.datatype),("?","?"))
    if n[1]=="drawing": by.setdefault(n[0],[]).append(p.points)
def draw(ax,box=None,lw=0):
    for lay,col,al in STY:
        P=by.get(lay,[])
        if box: P=[q for q in P if q[:,0].max()>box[0] and q[:,0].min()<box[2] and q[:,1].max()>box[1] and q[:,1].min()<box[3]]
        ax.add_collection(PolyCollection(P,facecolors=col,edgecolors="none",alpha=al,linewidths=0))
    ax.set_aspect("equal")
    if box: ax.set_xlim(box[0],box[2]); ax.set_ylim(box[1],box[3])
Y={k:v/1000 for k,v in R.Y.items()}; H=R.H/1000; DW=R.DW/1000
fig,ax=plt.subplots(figsize=(7.1,9.6)); draw(ax,(-10.5,-20.5,121,169.5))
lab=[("PLA instruction decoder (pseudo-NMOS)",34,Y["PLA"]-9,0),("clock and enable buffers",15,Y["AUX"]+H/2,0),("control latch ($\\phi_1$)",39,Y["CTL"]+H/2,0),("8-bit log shifter (PS7)",39,Y["SH"]+16.4,0),
     ("ACC1 latch ($\\phi_1$)",39,Y["ACC1"]+H/2,0),("ACC2 latch ($\\phi_2$)",39,Y["ACC2"]+H/2,0),("tristate bus driver",39,Y["TDRV"]+H/2,0),("bus latch ($\\phi_1$)",39,Y["BUSL"]+H/2,0),
     ("3:1 multiplexer",39,Y["MUX"]+H/2,0),("8-bit adder / subtractor (PS6)",39,Y["ADD"]+5.5,0),("8$\\times$8 SRAM (PS8)",R.MEM_X/1000+15.4,R.MEM_Y/1000+15.2,0)]
for t,x,y,r in lab: ax.text(x,y,t,ha="center",va="center",fontsize=7.5,bbox=dict(fc="white",ec="0.3",lw=0.4,alpha=0.88,pad=1.5))
ax.annotate("VDD / GND\nM3 straps",(81.2,100),(92,100),fontsize=7,va="center",arrowprops=dict(arrowstyle="-",lw=0.5))
ax.annotate("control and clock trunks (M3)",(-6.9,150),(-10.3,178.5),fontsize=7,ha="left",va="center",arrowprops=dict(arrowstyle="-",lw=0.5))
ax.annotate("bus<7:0> (M2)",(95,125.2),(96,117),fontsize=7,arrowprops=dict(arrowstyle="-",lw=0.5))
ax.annotate("memory control,\naddress, clocks (M3)",(85.4,60),(92,60),fontsize=7,va="center",arrowprops=dict(arrowstyle="-",lw=0.5))
ax.text(1,172,"bit 7",fontsize=7); ax.text(72,172,"bit 0",fontsize=7); ax.set_ylim(-20.5,181)
ax.plot([100,120],[-15,-15],"k",lw=1.5); ax.text(110,-13.5,"20 $\\mu$m",ha="center",fontsize=7)
hs=[plt.Rectangle((0,0),1,1,fc=c_,alpha=a) for l,c_,a in STY]; ax.legend(hs,["n-well","diffusion","poly","metal 1","metal 2","metal 3","metal 4"],loc="lower right",bbox_to_anchor=(1.0,0.06),fontsize=7,frameon=False,ncol=1)
ax.axis("off"); fig.savefig("figs/lay_core.png",dpi=420,bbox_inches="tight",pad_inches=0.02); plt.close(fig)
# zooms: one bit slice of each new cell + PLA + routing channel
def zoom(name,box,w,h,ann=()):
    fig,ax=plt.subplots(figsize=(w,h)); draw(ax,box)
    for t,x,y in ann: ax.text(x,y,t,fontsize=6.5,ha="center",va="center",bbox=dict(fc="white",ec="none",alpha=0.8,pad=0.8))
    ax.axis("off"); fig.savefig("figs/%s.png"%name,dpi=500,bbox_inches="tight",pad_inches=0.01); plt.close(fig)
W=9.79
zoom("lay_latch",(0,Y["ACC2"]-0.1,W,Y["ACC2"]+H+0.1),2.2,2.5)
zoom("lay_mux3",(0,Y["MUX"]-0.1,W,Y["MUX"]+H+0.1),2.2,2.5)
zoom("lay_tdrv",(0,Y["TDRV"]-0.1,W,Y["TDRV"]+H+0.1),2.2,2.5)
zoom("lay_ckbuf",(0,Y["AUX"]-0.1,W,Y["AUX"]+H+0.1),2.2,2.5)
zoom("lay_pla",(-0.5,-19.6,69.2,11.1),7.1,3.2)
zoom("lay_route",(-0.5,Y["TDRV"]+H-3.2,3*W+0.5,Y["BUSL"]+4.2),7.1,3.0)
zoom("lay_addtop",(-4.5,Y["MUX"]+H-1,2*W+1,Y["ADD"]+11.3),3.4,2.5)
print("ok")
