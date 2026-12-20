# ---
# jupyter:
#   nbsphinx:
#     execute: never
# ---

# %% [markdown]
"""
# Axial Seamount: dv/v during inflation, and the 2018–2019 transition

Reproduces Lee, Tan, Russell, Tolstoy & Waldhauser (2024), GRL 51,
e2024GL108883, doi:10.1029/2024GL108883, with MSNoise 2: 5 cabled OBS of the
OOI array, ZZ, 14-day stacks, MWCS in 3 bands. Compares the paper's settings
(one-bit before whitening) with MSNoise defaults, reads the wavelet dv/v per
octave, and checks the station clocks.

**Run first:** `project_paper.yaml` and `project_recommended.yaml`, e.g.
`python scripts/run_projects.py WORKDIR --only 2024_Lee_AxialSeamount`,
then set `MRP_PAPER_DIR` and `MRP_REC_DIR` to the two run folders.
"""

# %%
import os
import pickle

import matplotlib.pyplot as plt
import numpy as np
import pandas as pd

from msnoise.project import MSNoiseProject
from msnoise.results import MSNoiseResult

RUNS = {"paper": os.environ.get("MRP_PAPER_DIR"),
        "recommended": os.environ.get("MRP_REC_DIR")}
assert all(RUNS.values()), "Run both projects and set MRP_PAPER_DIR, MRP_REC_DIR"
BANDS = {1: "0.1-1 Hz", 2: "1-2 Hz", 3: "2-3.9 Hz"}


def mwcs_dvv(run, k):
    project = MSNoiseProject.from_current(RUNS[run])
    os.chdir(project.project_dir)
    r = MSNoiseResult.from_names(project.db, [
        "preprocess_1", "cc_1", f"filter_{k}", "stack_1", "refstack_1",
        f"mwcs_{k}", f"mwcs_dtt_{k}", f"mwcs_dtt_dvv_{k}"])
    return r.get_dvv("CC", "ZZ", ("14D", "1D"))


# %% [markdown]
"""
## MWCS per band: yearly medians and slopes before and after the transition

Paper: −0.3 to −0.05 %/yr in 2016–2018, then +0.01 to +0.06 %/yr from 2019,
1–2 Hz being the main band. With the 8 Hz MHZ channel, 2–3.9 Hz gives no values.
"""

# %%
def slope(s, t0, t1):
    s = s[t0:t1].dropna()
    if len(s) < 30:
        return np.nan
    x = (s.index - s.index[0]).days / 365.25
    return np.polyfit(x, s.values, 1)[0]


rows = []
series = {}
for run in RUNS:
    for k, band in BANDS.items():
        try:
            d = mwcs_dvv(run, k)
        except Exception as e:  # band without values
            print(run, band, "no dv/v:", type(e).__name__)
            continue
        m = d["median"].to_series()
        m.index = pd.to_datetime(m.index)
        series[(run, band)] = m
        yearly = m.groupby(m.index.year).median()
        rows.append({"run": run, "band": band, "days": int(m.notna().sum()),
                     "slope 2016-mid2018 (%/yr)": slope(m, "2016-01-01", "2018-07-01"),
                     "slope 2019-2022 (%/yr)": slope(m, "2019-01-01", "2023-01-01"),
                     **{str(y): v for y, v in yearly.items() if 2016 <= y <= 2022}})
pd.DataFrame(rows).round(3)

# %%
fig, ax = plt.subplots(figsize=(9, 3.5), constrained_layout=True)
for run, c in (("paper", "#d1495b"), ("recommended", "#1b6ca8")):
    m = series.get((run, "1-2 Hz"))
    if m is not None:
        ax.plot(m.rolling("90D", center=True, min_periods=30).median(), color=c, label=run)
ax.axvspan(pd.Timestamp("2018-07-01"), pd.Timestamp("2019-03-01"), color="0.92", zorder=-2)
ax.axhline(0, color="0.5", lw=0.5)
ax.set_ylabel("dv/v (%)")
ax.set_title("MWCS 1-2 Hz, 90-day running median", loc="left")
ax.legend(frameon=False)

# %% [markdown]
"""
## Wavelet, one transform 0.1–3.9 Hz, dv/v per octave (recommended run)

`dvv_freq_agg: octave` gives each octave equal weight in the mean; `dvv_oct`
holds one series per octave.
"""

# %%
project = MSNoiseProject.from_current(RUNS["recommended"])
os.chdir(project.project_dir)
r = MSNoiseResult.from_names(project.db, [
    "preprocess_1", "cc_1", "filter_4", "stack_1", "refstack_1",
    "wavelet_1", "wavelet_dtt_1", "wavelet_dtt_dvv_1"])
pairs = r.get_dvv_pairs("CC", "ZZ", ("14D", "1D"))
oct_med = pairs.dvv_oct.median("pair")
fig, ax = plt.subplots(figsize=(9, 3.5), constrained_layout=True)
for k in range(oct_med.sizes["fband"]):
    s = oct_med.isel(fband=k).to_series()
    s.index = pd.to_datetime(s.index)
    ax.plot(s.rolling("90D", center=True, min_periods=30).median(),
            label=f"{pairs.fband_min.values[k]:.2f}-{pairs.fband_max.values[k]:.2f} Hz")
ax.axhline(0, color="0.5", lw=0.5)
ax.set_ylabel("dv/v (%)")
ax.legend(frameon=False, ncol=3, fontsize=8)

# %% [markdown]
"""
## Clock check (paper run, 14-day stacks)

Symmetric lag shifts of the causal and acausal sides. A clock error moves one
station against all others; here nothing exceeds a fraction of a sample.
"""

# %%
project = MSNoiseProject.from_current(RUNS["paper"])
os.chdir(project.project_dir)
clock = {}
for k, (fmin, fmax) in ((1, (0.1, 1.0)), (2, (1.0, 2.0))):
    r = MSNoiseResult.from_names(project.db, ["preprocess_1", "cc_1", f"filter_{k}", "stack_1"])
    res = r.get_clock(components="ZZ", mov_stack=("14D", "1D"), fmin=fmin, fmax=fmax,
                      vmin=0.3, vmax=3.0, min_lag=20.0, mode="lapse", reference_qc=False)
    f = res["fit"]
    print(f"{fmin}-{fmax} Hz")
    print(f.assign(drift_ms_day=f.drift_s_per_day * 1e3,
                   resid_ms=f.residual_std * 1e3)[["drift_ms_day", "resid_ms", "jumps"]].round(3))
    clock[("stack", k)] = {"delta": res["delta"], "fit": f}
# read by figures/make_figures.py
pickle.dump(clock, open(os.path.join(RUNS["paper"], "clock.pkl"), "wb"))
