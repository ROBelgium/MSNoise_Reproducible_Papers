import os, numpy as np, xarray as xr, matplotlib
matplotlib.use("Agg"); import matplotlib.pyplot as plt
R="/tmp/claude-0/s/635795007303/scratchpad/perma/zugs3/OUTPUT/preprocess_1/cc_1/filter_1/stack_1"
EP={"refstack_1":("2006-01-01","2018-12-31","Trillium epoch (ref 2008–2016)"),
    "refstack_2":("2019-01-01","2026-12-31","L4 epoch (ref 2020–2025)")}
DTT="wavelet_dtt_2"   # 1–10 s, matched to stretching 5–14 s? no: 1–10 s
def get(ref, step, sub, comp):
    f=f"{R}/{ref}/{step}/{sub}/_output/30D_2D/dvv_pairs_SC_{comp}.nc"
    return xr.open_dataset(f) if os.path.exists(f) else None
comps=["EN","EZ","NZ"]
fig,axs=plt.subplots(3,2,figsize=(14,9))
C={"str":"#444444","med":"#1f77b4","wmed":"#d62728","oct":"#2ca02c","lo":"#9467bd","hi":"#ff7f0e"}
for c,(ref,(t0,t1,lab)) in enumerate(EP.items()):
    for r,comp in enumerate(comps):
        ax=axs[r,c]
        s=get(ref,"stretching_1","stretching_dvv_1",comp)
        md=get(ref,f"wavelet_1/{DTT}","wavelet_dtt_dvv_1",comp)
        wm=get(ref,f"wavelet_1/{DTT}","wavelet_dtt_dvv_2",comp)
        sl=slice(t0,t1)
        def pl(da,**k):
            da=da.sel(times=sl); ax.plot(da.times,da-da.mean(),**k)
        if s is not None: pl(s.dvv[0],color=C["str"],lw=1.0,label="stretching (5–14 s window)")
        pl(wm.dvv[0],color=C["wmed"],lw=1.2,label="wavelet wmedian (1/ERR²)")
        pl(md.dvv[0],color=C["med"],lw=1.0,label="wavelet median")
        o=md.dvv_oct[0]
        pl(o.mean("fband"),color=C["oct"],lw=1.6,label="wavelet octave (new)")
        pl(o.isel(fband=0),color=C["lo"],lw=0.6,alpha=.7,label="octave 2–4 Hz")
        pl(o.isel(fband=1),color=C["hi"],lw=0.6,alpha=.7,label="octave 4–8 Hz")
        import msnoise.core.io as io
        oe=o.sel(times=sl); g,l,ch,com=io.octave_gain(oe.values.T,oe.times.values,("30D","2D"))
        gt=("2–4 Hz varies %.1f× (×/÷%.2f) more than 4–8 Hz… on the others; coherence %.2f"
            %(g[0],np.exp(l[0]),ch[0]) if com[0] else "no common signal between octaves (< 3σ)")
        gt=gt.replace("… on the others","")
        v=np.concatenate([(x.sel(times=sl)-x.sel(times=sl).mean()).values.ravel() for x in [wm.dvv[0],md.dvv[0],o.isel(fband=0)]])
        v=v[np.isfinite(v)]; lo_,hi_=np.percentile(v,[0.5,99.5]); ax.set_ylim(lo_-0.2,hi_+0.2)
        ax.set_title(f"{comp} — {lab}\n{gt}",fontsize=9)
        ax.grid(alpha=.3)
        if c==0: ax.set_ylabel("dv/v (%), demeaned")
axs[0,0].legend(fontsize=7,ncol=2,loc="lower left")
fig.suptitle("BW.ZUGS single-station, 2–8 Hz, 30D_2D, coda 1–10 s: band aggregations of one WCT run",fontsize=11)
fig.tight_layout(); out="/tmp/claude-0/s/635795007303/scratchpad/oct/zugs_octave_compare.png"
fig.savefig(out,dpi=130); print(out)
# peak-to-peak numbers (5–95 %) per method
for ref,(t0,t1,lab) in EP.items():
    for comp in comps:
        md=get(ref,f"wavelet_1/{DTT}","wavelet_dtt_dvv_1",comp); wm=get(ref,f"wavelet_1/{DTT}","wavelet_dtt_dvv_2",comp)
        s=get(ref,"stretching_1","stretching_dvv_1",comp)
        def pp(da):
            v=da.sel(times=slice(t0,t1)).values; v=v[np.isfinite(v)]
            return np.percentile(v,95)-np.percentile(v,5) if len(v) else np.nan
        o=md.dvv_oct[0]
        print(ref,comp,"str %.2f wmed %.2f med %.2f oct %.2f lo %.2f hi %.2f"%(pp(s.dvv[0]),pp(wm.dvv[0]),pp(md.dvv[0]),pp(o.mean("fband")),pp(o.isel(fband=0)),pp(o.isel(fband=1))))
