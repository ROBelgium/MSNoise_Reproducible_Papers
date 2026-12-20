import os, numpy as np, xarray as xr, matplotlib
matplotlib.use("Agg"); import matplotlib.pyplot as plt, matplotlib.dates as mdates
R="/tmp/claude-0/s/635795007303/scratchpad/perma/jam19/OUTPUT/preprocess_1/cc_1"
O="/tmp/claude-0/s/635795007303/scratchpad/jam19fig"
C=[3,4,5,6,7,8,9,10,11,12,13,14,15,17,19,22,25,30]
def ld(k,s=2,r=2):
    ms={1:"2D_1D",2:"5D_1D",3:"10D_1D"}[s]
    f=f"{R}/filter_{k}/stack_{s}/refstack_{r}/mwcs_{k}/mwcs_dtt_{k}/mwcs_dtt_dvv_{k}/_output/{ms}/dvv_pairs_CC_ZZ.nc"
    return xr.open_dataset(f)
plt.rcParams.update({"font.size":9,"axes.spines.top":False,"axes.spines.right":False})
# --- Fig 1: channel availability
lines=open("/tmp/claude-0/s/635795007303/scratchpad/dl_check/cov.txt").read().splitlines()
S=lines[0].split()[1:]; rows=[l.split() for l in lines[1:]]
months=[r[0] for r in rows]
fig,ax=plt.subplots(figsize=(9,2.8))
for j,s in enumerate(S):
    for i,r in enumerate(rows):
        c=r[1+j]
        for k,(ch,col,dy) in enumerate((("Z","#1b6ca8",0.22),("E","#d1495b",0),("N","#8a8a8a",-0.22))):
            v=c[k]
            if v!=".": ax.add_patch(plt.Rectangle((i,j+dy-0.09),0.9,0.18,color=col,alpha=1 if v.isupper() else 0.4,lw=0))
ax.set_xlim(0,len(months)); ax.set_ylim(-0.6,len(S)-0.4)
ax.set_yticks(range(len(S))); ax.set_yticklabels(S)
ax.set_xticks(np.arange(len(months))[::2]+0.45); ax.set_xticklabels(months[::2],rotation=45,ha="right")
for ch,col in (("HHZ","#1b6ca8"),("HHE","#d1495b"),("HHN","#8a8a8a")): ax.plot([],[],"s",color=col,label=ch)
ax.legend(ncol=3,loc="upper left",bbox_to_anchor=(0,1.18),frameon=False)
ax.set_title("7J at EarthScope: channels with data (one 10-min window every 5 days; pale = some days)",loc="left",pad=18)
fig.tight_layout(); fig.savefig(f"{O}/jam19_channels.png",dpi=130); plt.close(fig)
# --- Fig 2: time series, selected bands, both pairs
fig,axs=plt.subplots(2,1,figsize=(9,6),sharex=True)
for ax,P,bands,tt in ((axs[0],"7J.R1B.--:7J.R2B.--",[7,8,12,15],"R1B–R2B: the only ZZ pair through summer 2014 (thaw)"),
                      (axs[1],"7J.R2B.--:7J.R2C.--",[6,7,8,12,13,15],"R2B–R2C: freeze-back, autumn 2014 → winter")):
    cmap=plt.get_cmap("viridis")
    for i,fc in enumerate(bands):
        d=ld(C.index(fc)+1)
        if P not in d.pair.values: continue
        v=d.dvv.sel(pair=P); e=d.err.sel(pair=P); col=cmap(i/max(1,len(bands)-1))
        ax.plot(v.times,v,color=col,lw=1.2,label=f"{fc} Hz")
        ax.fill_between(v.times.values,(v-e).values,(v+e).values,color=col,alpha=0.12,lw=0)
    ax.axhline(0,color="k",lw=0.5); ax.set_ylabel("dv/v (%)"); ax.set_title(tt,loc="left")
    ax.legend(ncol=6,frameon=False,fontsize=8,loc="upper left")
    ax.set_ylim(-40,40)
axs[0].axvspan(np.datetime64("2014-08-01"),np.datetime64("2014-09-30"),color="0.9",zorder=-1)
axs[0].text(np.datetime64("2014-08-03"),-36,"paper: up to −6 % at 12 and 15 Hz",fontsize=8)
axs[1].xaxis.set_major_formatter(mdates.DateFormatter("%Y-%m"))
fig.suptitle("James et al. 2019 with MSNoise 2: 5-day stacks, adjacent references reconstructed (band ±1σ)",x=0.01,ha="left",fontsize=10)
fig.tight_layout(); fig.savefig(f"{O}/jam19_bands.png",dpi=130); plt.close(fig)
# --- Fig 3: band x time, R1B-R2B, 5D and 10D
fig,axs=plt.subplots(1,2,figsize=(10,4),sharey=True)
for ax,s,lab in ((axs[0],2,"5-day"),(axs[1],3,"10-day")):
    P="7J.R1B.--:7J.R2B.--"; M=[]
    for k in range(1,19):
        d=ld(k,s,s); v=d.dvv.sel(pair=P).sel(times=slice("2014-04-01","2014-12-01")).resample(times="5D").median()
        M.append(v.values); T=v.times.values
    M=np.array(M)
    im=ax.pcolormesh(T,np.arange(18)+0.5,M,cmap="RdBu",vmin=-20,vmax=20,shading="nearest")
    ax.set_title(f"R1B–R2B, {lab} stacks",loc="left"); ax.xaxis.set_major_formatter(mdates.DateFormatter("%b"))
axs[0].set_yticks(np.arange(18)+0.5); axs[0].set_yticklabels([f"{c}" for c in C]); axs[0].set_ylabel("band centre (Hz)")
fig.colorbar(im,ax=axs,label="dv/v (%)",shrink=0.9)
fig.suptitle("Band by band, 2014: no coherent pattern across neighbouring bands",x=0.01,ha="left",fontsize=10)
fig.savefig(f"{O}/jam19_heatmap.png",dpi=130,bbox_inches="tight"); plt.close(fig)
print("ok")
