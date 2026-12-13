# ---
# jupyter:
#   nbsphinx:
#     execute: never
# ---

# %% [markdown]
"""
# SARA — seismic amplitude ratios of the 2 January 2010 intrusion

Reproduces the approach of Taisne, Brenguier, Shapiro & Ferrazzini (2011),
GRL 38, L04304: during the swarm before the eruption, the ratio of the 5–15 Hz
seismic intensity at two stations depends on the position of the swarm, not on
its strength. The ratios of all pairs move as the dike propagates.

**Run first:** `project_paper.yaml` (MSNoise `amplitude` step only), e.g.
`python scripts/run_projects.py 2011_Taisne_PitonDeLaFournaise`; then set
`PROJECT_DIR` below (or the environment variable `MRP_PROJECT_DIR`). No
result bundle yet.

DRAFT: site terms here are the median envelope of each station over the quiet
day before (2010-01-01); the paper calibrates them with coda waves.
"""

# %%
import os

PROJECT_DIR = os.environ.get("MRP_PROJECT_DIR")   # folder of the run of project_paper.yaml
BAND = "5-15"
QUIET = ("2010-01-01", "2010-01-01")      # site terms (DRAFT, see above)
CRISIS = ("2010-01-02", "2010-01-02")
WINDOW = "1min"             # smoothing of the intensities (DRAFT)
# from the RSAM below: swarm ~08:00–09:40 UTC, quiet ~09:40–10:20, eruption
# tremor from ~10:20 (DRAFT: check against the paper)
SWARM = ("2010-01-02T07:50", "2010-01-02T09:45")
TREMOR = "2010-01-02T10:20"

import itertools

import matplotlib.dates as mdates
import matplotlib.pyplot as plt
import numpy as np
import pandas as pd

from msnoise.project import MSNoiseProject

assert PROJECT_DIR, "Run project_paper.yaml first and set PROJECT_DIR"
project = MSNoiseProject.from_current(PROJECT_DIR)   # a run folder (db.ini)
os.chdir(project.project_dir)   # the output folder is relative to the project
r = project.list("amplitude")[0]
seeds = sorted(r.get_envelope().keys())
print(r, seeds)

# %% [markdown]
"""
## 1 · Seismic intensity at each station (RSAM, 1 min)

The swarm (volcano-tectonic events) raises all stations together from about
08:00 UTC; it stops about 09:40, and the eruption tremor starts about 10:20.
Grey: the swarm window of the ratios below; red: tremor onset.
"""

# %%
rsam = {s: r.get_rsam(s, BAND, *CRISIS, window=WINDOW) for s in seeds}
fig, ax = plt.subplots(figsize=(11, 4))
for s, da in rsam.items():
    ax.semilogy(da.times, da, lw=0.7, label=s)
ax.axvspan(pd.Timestamp(SWARM[0]), pd.Timestamp(SWARM[1]), color="0.85", zorder=0)
ax.axvline(pd.Timestamp(TREMOR), color="tab:red", lw=1)
ax.set(ylabel=f"RSAM {BAND} Hz, {WINDOW} [m/s]")
ax.xaxis.set_major_formatter(mdates.DateFormatter("%H:%M"))
ax.legend(fontsize=7, ncol=4); fig.tight_layout(); plt.show()
t0, t1 = pd.Timestamp(SWARM[0]), pd.Timestamp(SWARM[1])

# %% [markdown]
"""
## 2 · Site terms

Median envelope of each station over the quiet day: divides out the
constant site and instrument differences (the paper uses coda waves).
"""

# %%
site = {s: float(r.get_rsam(s, BAND, *QUIET, window=WINDOW).median()) for s in seeds}
pd.Series(site, name="site term [m/s]")

# %% [markdown]
"""
## 3 · Amplitude ratios during the swarm

**Pairs:** log10 of A/B for every pair, each corrected by its site term
(``get_sara_ratio(..., site_terms=...)``), 5-min running medians. A swarm that
stays in place keeps the ratios constant; a migrating swarm changes them, with
a sign set by the station it approaches. Right: the ratios of the eruption
tremor (median from one hour after its onset), i.e. of the eruptive fissure.
"""

# %%
pairs = list(itertools.combinations(seeds, 2))
fig, (ax, ax2) = plt.subplots(1, 2, figsize=(12, 5.5), sharey=True,
                              gridspec_kw={"width_ratios": [3, 1]})
for a, b in pairs:
    sara = r.get_sara_ratio(a, b, BAND, *CRISIS, site_terms=site, window=WINDOW)
    lbl = f"{a.split('.')[1]}/{b.split('.')[1]}"
    sw = np.log10(sara.sel(times=slice(t0, t1))).to_series().rolling("5min").median()
    line, = ax.plot(sw.index, sw.values, lw=0.9, label=lbl)
    tr = sara.sel(times=slice(pd.Timestamp(TREMOR) + pd.Timedelta("1h"), None))
    ax2.plot([0, 1], [float(np.log10(tr).median())] * 2, color=line.get_color(), lw=2)
ax.axhline(0, color="0.5", lw=0.8)
ax.set(ylabel="log10 amplitude ratio (site-corrected)",
       title=f"SARA {BAND} Hz, swarm ({WINDOW} windows, 5-min medians)")
ax.xaxis.set_major_formatter(mdates.DateFormatter("%H:%M"))
ax.legend(fontsize=6, ncol=4)
ax2.set(title="eruption tremor (median)", xticks=[])
fig.tight_layout(); plt.show()

# %% [markdown]
"""
**Each station against the network**, the whole day: the site-corrected
envelope of a station over the geometric mean of all (one line per station
instead of 28 pairs). Before the swarm, SNE (summit) dominates; during it the
ratios drift; with the tremor, UV05 (Dolomieu south-west) dominates. Grey:
swarm window; red: tremor onset.
"""

# %%
corr = pd.DataFrame({s.split(".")[1]: r.get_rsam(s, BAND, *SWARM, window=WINDOW).to_series()
                     / site[s] for s in seeds})
logc = np.log10(corr)
rel = logc.sub(logc.mean(axis=1), axis=0).rolling("5min").median()
ax = rel.plot(figsize=(11, 4), lw=1.2)
ax.axhline(0, color="0.5", lw=0.8)
ax.axvspan(pd.Timestamp(SWARM[0]), pd.Timestamp(SWARM[1]), color="0.85", zorder=0)
ax.axvline(pd.Timestamp(TREMOR), color="tab:red", lw=1)
ax.set(ylabel="log10 (station / network mean)", xlabel="",
       title="Site-corrected intensity of each station relative to the network")
ax.legend(fontsize=7, ncol=4); plt.tight_layout(); plt.show()

# %% [markdown]
"""
## To do (against the paper)

- stations and pairs of the paper's figures;
- smoothing window of the intensities;
- coda-wave site terms (Taisne et al. 2011, after Aki & Ferrazzini 2000);
- source location from the ratios (Q = 170, β = 1700 m/s, f = 10 Hz,
  body waves, as quoted by James et al. 2023): a grid search of the dike
  path, as a possible later MSNoise step under ``amplitude_1/``.
"""
