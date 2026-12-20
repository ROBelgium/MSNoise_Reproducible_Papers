# ---
# jupyter:
#   nbsphinx:
#     execute: never
# ---

# %% [markdown]
"""
# A mountain that freezes and thaws: Zugspitze, one station

Reproduces Lindner, Wassermann & Igel (2021), GRL 48, e2021GL094659,
doi:10.1029/2021GL094659, with MSNoise.

One three-component station, BW.ZUGS, at the Schneefernerhaus (2650 m), in
permafrost rock below the summit of the Zugspitze. The cable cars and the
building make noise from 2 to 8 Hz every day. Correlating the station's own
components (E with N, E with Z, N with Z) gives a waveform that changes with
the season: the rock is faster when frozen.

The station changed sensor twice and moved about 60 m in 2019, so there is
one project per epoch: `project_paper_l4.yaml` (2006–2017) and
`project_paper_trillium.yaml` (2019–2026).

**Run first:** one of the two, e.g.
`python scripts/run_projects.py WORKDIR --only 2021_Lindner_Zugspitze`,
then set `MRP_PROJECT_DIR` to the run folder.
"""

# %%
import os

import matplotlib.pyplot as plt
import numpy as np
import pandas as pd

from msnoise.project import MSNoiseProject

PROJECT_DIR = os.environ.get("MRP_PROJECT_DIR")   # folder of the run of one project file
assert PROJECT_DIR, "Run project_paper_l4.yaml or project_paper_trillium.yaml first and set MRP_PROJECT_DIR"
project = MSNoiseProject.from_current(PROJECT_DIR)
os.chdir(project.project_dir)
plt.rcParams.update({"axes.grid": True, "grid.alpha": 0.3})

MS = ("30D", "2D")
COMPS = ("EN", "EZ", "NZ")
WINDOWS = {"stretching_1": "0.3–1.5 s", "stretching_2": "1.5–3 s",
           "stretching_3": "0.3–3 s", "stretching_4": "3–10 s"}
FILTERS = {"filter_1": "2–8 Hz", "filter_2": "2–4 Hz", "filter_3": "4–8 Hz"}


def dvv(filt, step, comp):
    """dv/v series (percent) of one single-station component pair, or None."""
    for r in project.list("stretching_dvv"):
        if filt in r.lineage_names and step in r.lineage_names and "refstack_1" in r.lineage_names:
            ds = r.get_dvv_pairs("SC", comp, MS)
            if ds is None:
                return None
            s = ds["dvv"].isel(pair=0).to_series()
            s.index = pd.to_datetime(s.index)
            return s
    return None


def seasonal(s):
    """Monthly median after removing a 365-day running mean; peak-to-peak."""
    s = s.dropna()
    detr = s - s.rolling("365D", center=True, min_periods=60).mean()
    clim = detr.groupby(detr.index.month).median()
    return clim, clim.max() - clim.min()


def trend(s):
    """Slope of the annual means (%/yr), years with at least half the data."""
    s = s.dropna()
    ann, n = s.groupby(s.index.year).mean(), s.groupby(s.index.year).size()
    ann = ann[n > 0.5 * n.max()]
    return np.polyfit(ann.index.values.astype(float), ann.values, 1)[0]


# %% [markdown]
"""
## 1 · Twenty years of one component pair

Early coda (0.3–3 s), 2–8 Hz, 30-day stacks, against the fixed reference of
the epoch.
"""

# %%
fig, ax = plt.subplots(figsize=(12, 3.8))
for comp in COMPS:
    s = dvv("filter_1", "stretching_3", comp)
    if s is not None:
        ax.plot(s.index, s, lw=0.8, label=comp)
ax.set(ylabel="dv/v (%)", ylim=(-3, 3), title="BW.ZUGS, 2–8 Hz, 0.3–3 s")
ax.legend(ncol=3, fontsize=8)
plt.show()

# %% [markdown]
"""
## 2 · Where is the seasonal signal?

Peak-to-peak of the mean annual cycle for each lag window and frequency
band, and the trend of the annual means. The paper reports about 3 % and
−0.1 %/yr.
"""

# %%
rows = []
for f, fl in FILTERS.items():
    for st, wl in WINDOWS.items():
        for comp in COMPS:
            s = dvv(f, st, comp)
            if s is None or s.notna().sum() < 100:
                continue
            _, pp = seasonal(s)
            rows.append(dict(band=fl, window=wl, comp=comp, seasonal_pp=pp, trend=trend(s)))
T = pd.DataFrame(rows)
print(T.groupby(["band", "window"])[["seasonal_pp", "trend"]].median().round(3))

# %%
fig, axes = plt.subplots(1, len(FILTERS), figsize=(14, 3.6), sharey=True)
for ax, (f, fl) in zip(axes, FILTERS.items()):
    for st, wl in WINDOWS.items():
        cl = [seasonal(s)[0] for c in COMPS if (s := dvv(f, st, c)) is not None]
        if cl:
            ax.plot(range(1, 13), pd.concat(cl, axis=1).median(axis=1), "o-", ms=3, label=wl)
    ax.set(title=fl, xticks=range(1, 13), xlabel="month")
axes[0].set_ylabel("dv/v (%), detrended")
axes[0].legend(fontsize=8)
plt.show()

# %% [markdown]
"""
Fast in winter and spring (January–April), slow in summer and autumn
(June–October), as in the paper, which relates it to the thaw of the active
layer of the rock. The signal lives in the early coda; the late coda
(3–10 s) changes little.
"""

# %% [markdown]
"""
## 3 · The wavelet, band by band

One wavelet transform (2–8 Hz), and several dv/v steps reading the same
dt/t: the whole band (median, and the default weighted median), and 2–3,
3–5, 5–8 Hz. The weighted median favours the high frequencies (more cycles
in the window, smaller errors); here they change least.
"""

# %%
WWIN = {"wavelet_dtt_1": "0.3–3 s", "wavelet_dtt_2": "1–10 s"}
WAGG = {"wavelet_dtt_dvv_1": "2–8 Hz median", "wavelet_dtt_dvv_2": "2–8 Hz wmedian",
        "wavelet_dtt_dvv_3": "2–3 Hz", "wavelet_dtt_dvv_4": "3–5 Hz", "wavelet_dtt_dvv_5": "5–8 Hz"}
rows = []
for r in project.list("wavelet_dtt_dvv"):
    ln = r.lineage_names
    w = next((v for k, v in WWIN.items() if k in ln), None)
    a = next((v for k, v in WAGG.items() if k in ln), None)
    if w is None or a is None:
        continue
    for comp in COMPS:
        ds = r.get_dvv_pairs("SC", comp, MS)
        if ds is None:
            continue
        s = ds["dvv"].isel(pair=0).to_series()
        s.index = pd.to_datetime(s.index)
        if s.notna().sum() > 100:
            rows.append(dict(window=w, dvv=a, comp=comp, seasonal_pp=seasonal(s)[1]))
W = pd.DataFrame(rows)
print(W.pivot_table(index="dvv", columns="window", values="seasonal_pp", aggfunc="median").round(2))
