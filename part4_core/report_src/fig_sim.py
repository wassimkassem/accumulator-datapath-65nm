import sys, numpy as np, matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
sys.path.insert(0,"../sim")
from prog import PROG, model
plt.rcParams.update({"font.family":"serif","font.size":7.5,"axes.linewidth":0.5,"xtick.major.width":0.5,"ytick.major.width":0.5,"lines.linewidth":0.6,"mathtext.fontset":"dejavuserif"})
def load(fn):
    a=np.genfromtxt(fn,delimiter=",",names=True); return a
def word(a,p,tt):
    i=np.searchsorted(a["time"],tt); return sum((1<<k) for k in range(8) if a["%s%d"%(p,k)][i]>0.6)
BL="#1f4e9c"; RD="#b22222"; GR="#2a7f3f"; OR="#c46a00"
def stack(ax,a,p,t,col):
    for k in range(8): ax.plot(t,a["%s%d"%(p,k)]/1.2*0.8+k,color=col,lw=0.45)
    ax.set_ylim(-0.3,8.1); ax.set_yticks([0.4,7.4]); ax.set_yticklabels(["0","7"],fontsize=6)
def wave(fn,T,c0,c1,out,h,title):
    a=load(fn); t=a["time"]*1e9; m=(t>=c0*T-1e-6)&(t<=c1*T); t=t[m]; a=a[m]; exp=model()
    fig,ax=plt.subplots(6,1,figsize=(7.1,h),sharex=True,gridspec_kw=dict(height_ratios=[0.8,1.15 if c1-c0>20 else 0.55,2.3,2.3,0.6,1.0],hspace=0.12))
    ax[0].plot(t,a["phi1"],color=BL,label="$\\phi_1$"); ax[0].plot(t,a["phi2"]-0.0,color=RD,label="$\\phi_2$"); ax[0].set_ylabel("clocks"); ax[0].legend(loc="upper right",ncol=2,fontsize=6,frameon=False,bbox_to_anchor=(1,1.45)); ax[0].set_yticks([0,1.2])
    ax[1].set_ylim(0,1); ax[1].set_yticks([]); ax[1].set_ylabel("instr.",rotation=0,ha="right",va="center")
    for n in range(c0,c1):
        op,f,d=PROG[n]; big=c1-c0>20; s=op+((" %d" if big else "\n%d")%f if op!="NOP" else "")
        ax[1].text((n+0.5)*T,0.5,s,ha="center",va="center",fontsize=5.6 if big else 7,linespacing=0.9,rotation=90 if big else 0)
        for x in ax: x.axvline(n*T,color="0.8",lw=0.3,zorder=0)
        if op in("LOAD","STORE","PUT") or exp[n][1] is not None:
            v=word(load_full,"bus_",(n+0.44)*T*1e-9); ax[2].text((n+0.5)*T,8.25,"%02X"%v,ha="center",fontsize=5.5 if c1-c0>20 else 7,color=GR)
        if exp[n][0] is not None:
            v=word(load_full,"acc",(n+0.995)*T*1e-9); ax[3].text((n+0.98)*T,8.25,"%02X"%v,ha="right",fontsize=5.5 if c1-c0>20 else 7,color=OR)
    stack(ax[2],a,"bus_",t,GR); ax[2].set_ylabel("bus<7:0>"); ax[2].set_ylim(-0.3,9.3)
    stack(ax[3],a,"acc",t,OR); ax[3].set_ylabel("acc<7:0>"); ax[3].set_ylim(-0.3,9.3)
    ax[4].plot(t,a["overflow"],color="k"); ax[4].set_ylabel("ovf"); ax[4].set_yticks([0,1.2])
    ax[5].plot(t,-a["Vddp"]*1e3,color="0.25",lw=0.4); ax[5].set_ylabel("$I_{DD}$ (mA)"); ax[5].set_xlabel("time (ns)"); ax[5].set_ylim(0,None)
    ax[0].set_xlim(c0*T,c1*T)
    for x in ax: x.tick_params(length=2); x.yaxis.set_label_coords(-0.045,0.5)
    for x in ax[:5]: x.spines["bottom"].set_visible(False); x.tick_params(bottom=False)
    for x in ax: x.spines["top"].set_visible(False); x.spines["right"].set_visible(False)
    fig.savefig(out,dpi=400,bbox_inches="tight",pad_inches=0.02); plt.close(fig)
load_full=load("../sim/results/waves_T4ns.csv"); wave("../sim/results/waves_T4ns.csv",4.0,0,35,"figs/sim_func.png",5.0,"")
load_full=load("../sim/results/waves_T0p8ns.csv"); wave("../sim/results/waves_T0p8ns.csv",0.8,9,24,"figs/sim_speed.png",4.6,"")
# critical path timeline (SUB 3, cycle 13)
st=[("ck1: clock buffer",0,59.6,BL),("ACC1 latch",59.6,89.3,OR),("shifter (zero shift)",89.3,204.2,OR),("memory read to bus",59.6,248.1,GR),("bus latch",248.1,289.4,GR),("adder / subtractor",289.4,456.0,RD),("3:1 mux to ACC2 input",456.0,513.2,"k")]
fig,ax=plt.subplots(figsize=(3.45,1.85))
for i,(l,a_,b_,c) in enumerate(st):
    ax.barh(len(st)-1-i,b_-a_,left=a_,color=c,height=0.55,alpha=0.85); ax.text(b_+6,len(st)-1-i,"%.0f ps"%b_,va="center",fontsize=6.5)
ax.set_yticks(range(len(st))); ax.set_yticklabels([s[0] for s in st][::-1]); ax.set_xlabel("time after the $\\phi_1$ edge (ps)"); ax.set_xlim(0,600)
ax.axvline(320,color="0.4",ls="--",lw=0.5); ax.text(323,6.45,"$\\phi_1$ falls\n(T = 0.8 ns)",fontsize=5.8,va="top",color="0.3")
for s in ("top","right"): ax.spines[s].set_visible(False)
fig.savefig("figs/crit.pdf",bbox_inches="tight",pad_inches=0.02); plt.close(fig)
# power vs frequency and per instruction
T=np.array([4,2,1.5,1.2,1.0,0.9,0.8]); P=np.array([743.8,1166.4,1452.1,1749.5,2049.0,2246.8,2492.6]); f=1e3/T
k,p0=np.polyfit(f,P,1); print("fit: P = %.1f uW + %.3f uW/MHz * f"%(p0,k), " Ceff = %.2f pF"%(k*1e-6/1e6/1.44*1e12))
fig,ax=plt.subplots(1,2,figsize=(7.1,1.9),gridspec_kw=dict(width_ratios=[1,1.5],wspace=0.25))
ax[0].plot(f,P/1e3,"o",ms=3,color=BL); ff=np.linspace(0,1400,10); ax[0].plot(ff,(p0+k*ff)/1e3,color="0.4",lw=0.6,ls="--")
ax[0].plot([1e3/0.7,1e3/0.6],[2.8093,3.2357],"x",ms=4,color=RD); ax[0].text(1440,2.62,"fail",color=RD,fontsize=6.5)
ax[0].text(60,2.55,"$P = %.2f$ mW $+$ %.2f $\\mu$W/MHz $\\cdot f$"%(p0/1e3,k),fontsize=6.5); ax[0].set_xlabel("clock frequency (MHz)"); ax[0].set_ylabel("average power (mW)"); ax[0].set_xlim(0,1750); ax[0].set_ylim(0,3.5)
ops=["NOP","LOAD","SHIFT","STORE","GET","PUT","SUB","ADD"]
d250=dict(LOAD=(638,746),GET=(790,928),PUT=(796,894),STORE=(743,915),ADD=(873,1023),SUB=(869,910),SHIFT=(727,826),NOP=(578,639))
d125=dict(LOAD=(1820,2428),GET=(2871,3360),PUT=(2532,3007),STORE=(2485,3201),ADD=(3246,4180),SUB=(3097,3305),SHIFT=(2447,2975),NOP=(1643,1936))
x=np.arange(len(ops)); w=0.38
for j,(dd,c,l) in enumerate(((d250,BL,"250 MHz"),(d125,RD,"1.25 GHz"))):
    ax[1].bar(x+(j-0.5)*w,[dd[o][0]/1e3 for o in ops],w,color=c,alpha=0.8,label=l+", mean"); ax[1].plot(x+(j-0.5)*w,[dd[o][1]/1e3 for o in ops],"_",color="k",ms=7,mew=0.9,label="worst cycle" if j==0 else None)
ax[1].set_xticks(x); ax[1].set_xticklabels(ops); ax[1].set_ylabel("power per cycle (mW)"); ax[1].legend(fontsize=6,frameon=False,ncol=3,loc="upper left"); ax[1].set_ylim(0,5.2)
for a_ in ax:
    for s in ("top","right"): a_.spines[s].set_visible(False)
fig.savefig("figs/power.pdf",bbox_inches="tight",pad_inches=0.02); plt.close(fig)
