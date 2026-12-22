import numpy as np, pandas as pd, matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
from msnoise.core.db import connect
from msnoise.results import MSNoiseResult
db = connect()
cfg = [(1, "stack_1", "refstack_1", ("30D","1D"), "0.1-0.4 Hz (30 d, static ref)"),
       (2, "stack_1", "refstack_1", ("30D","1D"), "0.4-1 Hz (30 d, static ref)"),
       (3, "stack_2", "refstack_2", ("5D","1D"), "1-2 Hz (5 d, rolling ref)"),
       (4, "stack_2", "refstack_2", ("5D","1D"), "2-4 Hz (5 d, rolling ref)")]
fig, axs = plt.subplots(4, 1, figsize=(11, 10), sharex=True)
out = {}
for ax, (k, stk, ref, ms, lab) in zip(axs, cfg):
    r = MSNoiseResult.from_names(db, ["preprocess_1", "cc_1", f"filter_{k}", stk, ref, f"mwcs_{k}", f"mwcs_dtt_{k}", f"mwcs_dtt_dvv_{k}"])
    ds = r.get_dvv(pair_type="SC", components="ALL" if False else None, mov_stack=ms) if False else None
    res = r.get_dvv(pair_type="SC", mov_stack=ms)
    if isinstance(res, dict):
        print(k, list(res.keys())[:6])
        series = {key: v["mean"].to_series() for key, v in res.items() if "mean" in v}
    else:
        series = {"all": res["mean"].to_series()}
    for key, s in series.items():
        ax.plot(s.index, s.values, lw=0.8, label=str(key))
        out[(k, str(key))] = s
    ax.axvline(pd.Timestamp("2014-08-16"), color="r", lw=0.8); ax.axvspan(pd.Timestamp("2014-08-16"), pd.Timestamp("2015-02-27"), color="0.9", zorder=0)
    ax.set_ylabel("dv/v (%)"); ax.set_title(lab, fontsize=9); ax.legend(fontsize=7)
fig.suptitle("Donaldson et al. 2019 reproduction, paper settings, MWCS, network mean (12 Z7 stations, EN/EZ/NZ)", fontsize=10)
fig.tight_layout(); fig.savefig("analysis/mwcs_dvv.png", dpi=90)
pd.to_pickle(out, "analysis/mwcs_dvv.pkl")
