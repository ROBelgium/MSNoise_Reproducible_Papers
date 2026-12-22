import numpy as np, pandas as pd, matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
from msnoise.core.db import connect
from msnoise.results import MSNoiseResult
db = connect()
cfg = [(1, "stack_1", "refstack_1", ("30D","1D")), (2, "stack_1", "refstack_1", ("30D","1D")),
       (3, "stack_2", "refstack_2", ("5D","1D")), (4, "stack_2", "refstack_2", ("5D","1D"))]
band = {1: "0.1-0.4", 2: "0.4-1", 3: "1-2", 4: "2-4"}
fig, axs = plt.subplots(4, 1, figsize=(11, 10), sharex=True)
steps = {}
for ax, (k, stk, ref, ms) in zip(axs, cfg):
    r = MSNoiseResult.from_names(db, ["preprocess_1", "cc_1", f"filter_{k}", stk, ref, f"stretching_{k}", f"stretching_dvv_{k}"])
    res = r.get_dvv(pair_type="SC", mov_stack=ms)
    comps = []
    for key, v in res.items():
        s = v["mean"].to_series(); comps.append(s)
        ax.plot(s.index, s.values, lw=0.7, label=key[1])
    net = pd.concat(comps, axis=1).mean(axis=1)
    pre = net["2013-09-01":"2014-08-15"]
    ax.set_title(f"{band[k]} Hz stretching, network mean per component; pre-dyke 5-95 %: {np.nanpercentile(pre,5):.2f} to {np.nanpercentile(pre,95):.2f} %", fontsize=9)
    ax.axvspan(pd.Timestamp("2014-08-16"), pd.Timestamp("2015-02-27"), color="0.9", zorder=0); ax.set_ylabel("dv/v (%)"); ax.legend(fontsize=7)
    if k == 2:
        dp = r.get_dvv_pairs(pair_type="SC", mov_stack=ms)
        print(type(dp), list(dp.keys())[:3] if isinstance(dp, dict) else dp)
        for key, d in (dp.items() if isinstance(dp, dict) else []):
            for p in d.pair.values:
                s = d["dvv"].sel(pair=p).to_series()
                a = s["2014-03-01":"2014-07-31"].mean(); b = s["2015-03-15":"2015-07-31"].mean()
                steps.setdefault(str(p), []).append(b - a)
fig.suptitle("Donaldson et al. 2019 reproduction, paper settings, stretching (cc >= 0.4)", fontsize=10)
fig.tight_layout(); fig.savefig("analysis/stretch_dvv.png", dpi=90)
st = pd.Series({p: np.nanmean(v) for p, v in steps.items()}).sort_values()
print("0.4-1 Hz step (Mar-Jul 2015 minus Mar-Jul 2014), % (mean of EN/EZ/NZ):"); print(st.round(3).to_string())
st.to_csv("analysis/step_04_1.csv")
