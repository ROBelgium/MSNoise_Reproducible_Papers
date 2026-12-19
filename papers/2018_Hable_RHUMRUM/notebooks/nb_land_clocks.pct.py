# ---
# jupyter:
#   nbsphinx:
#     execute: never
# ---

# %% [markdown]
"""
# When GPS fails: clock errors of four land stations on La Réunion

Reproduces the land part of Hable, Sigloch, Barruol, Stähler & Hadziioannou
(2018), GJI 214, 2014–2034, doi:10.1093/gji/ggy236, with MSNoise.

Four temporary RHUM-RUM stations (SALA, CBNM, POSS, MAID) lost their GPS
synchronisation. Their clocks drifted, then jumped by seconds to minutes. The
OVPF stations (CAM, CIL, MAT, MVL, PRO, HDL) kept GPS time: they are the
references.

A clock error $\\delta$ moves the whole correlation of a pair by
$\\Delta_{ij} = \\delta_j - \\delta_i$, on both sides; a velocity change
stretches it. MSNoise reads clock errors from the correlations:

- `get_clock`: each 5-day stack against the mean stack, per pair, then a
  network inversion per epoch with the references held at zero;
- `get_clock_jumps`: each daily correlation against a reference, by
  time-domain lag, then step detection.

**Run first:** `project_paper.yaml`, e.g.
`python scripts/run_projects.py WORKDIR --only 2018_Hable_RHUMRUM`, then set
`MRP_PROJECT_DIR` to the run folder.
"""

# %%
import os

import matplotlib.pyplot as plt
import numpy as np
import pandas as pd

from msnoise.project import MSNoiseProject

PROJECT_DIR = os.environ.get("MRP_PROJECT_DIR")   # folder of the run of project_paper.yaml
assert PROJECT_DIR, "Run project_paper.yaml first and set MRP_PROJECT_DIR"
project = MSNoiseProject.from_current(PROJECT_DIR)
os.chdir(project.project_dir)
r = project.list("stack")[0]

REF = ["PF.CAM", "PF.CIL", "PF.MAT", "PF.MVL", "PF.PRO", "PF.HDL"]
LAND = ["YV.SALA.00", "YV.CBNM.00", "YV.POSS.00", "YV.MAID.00"]
plt.rcParams.update({"axes.grid": True, "grid.alpha": 0.3})

# %% [markdown]
"""
## 1 · Are the references good?

A GPS-timed station is a reference only while its receiver locks.
`get_clock` first estimates each reference with another one fixed, for every
pair of references, and drops those that disagree with the majority.
"""

# %%
clk = r.get_clock(components=["ZZ"], mov_stack=("5D", "1D"), fmin=0.1, fmax=0.4,
                  vmin=0.5, vmax=4.0, mode="lapse", reference=REF, iterations=3)
print("references kept:", clk["reference"])
(clk["reference_qc"].assign(median_drift_ms_day=lambda d: d.median_drift_s_per_day * 1e3)
 [["median_drift_ms_day", "n_agree", "n_other", "ok"]].round(3))

# %% [markdown]
"""
All six OVPF stations agree within a few hundredths of a ms/day: they are
kept.

## 2 · Clock errors of the four stations (seconds)

Clock error per 5-day stack, relative to the references.
"""

# %%
delta = clk["delta"]
fig, axes = plt.subplots(len(LAND), 1, figsize=(11, 9), sharex=True)
for ax, s in zip(axes, LAND):
    x = delta[s].dropna()
    ax.plot(x.index, x, ".", ms=3)
    ax.set_ylabel("s")
    ax.set_title(s.split(".")[1], fontsize=10, loc="left")
fig.tight_layout()
plt.show()

# %% [markdown]
"""
- **SALA**: a jump of about −1 s right after the installation (GPS lock
  acquired days after the start, as the paper says), then a drift building to
  +0.3 s by October 2013, and jumps in February–March 2015.
- **CBNM**: flat until mid-2014, then drifting (the paper: from late June
  2014).
- **POSS**: nearly flat.
- **MAID**: a drift through 2013, then scattered points from January 2014.
  The 5-day stacks no longer match the reference at all: the clock jumped by
  far more than the measurement window. Section 3 measures it.

## 3 · Jumps, located on the daily correlations

`get_clock_jumps` compares each daily correlation with a reference built from
a quiet period (`ref_period`). With `window="full"` the lag is searched over
the whole ±300 s correlation, so that jumps of minutes are seen too.
"""

# %%
jumps = {}
for s in LAND:
    jumps[s] = r.get_clock_jumps(s, components=("ZZ",), fmin=0.1, fmax=0.4,
                                 threshold=0.3, max_lag=280.0, min_cc=0.2,
                                 window="full", ref_period=("2013-01-01", "2013-05-31"))
    print(s.split(".")[1], [(str(t)[:10], round(v, 2)) for t, v in jumps[s]["jumps"]])

# %%
fig, axes = plt.subplots(2, 1, figsize=(11, 6.5), sharex=True)
for ax, s, ylim in ((axes[0], "YV.MAID.00", (-20, 170)), (axes[1], "YV.SALA.00", (-2, 2))):
    d = jumps[s]["daily"]
    for c in d.columns:
        ax.plot(d.index, d[c], ".", ms=2, color="0.75")
    m = jumps[s]["median"]
    ax.plot(m.index, m, "k.", ms=3, label="median of the pairs")
    for t, v in jumps[s]["jumps"]:
        ax.axvline(t, color="C3", ls="--", lw=0.8)
    ax.set(ylim=ylim, ylabel="clock change (s)")
    ax.set_title(s.split(".")[1], fontsize=10, loc="left")
axes[0].legend()
fig.tight_layout()
plt.show()

# %% [markdown]
"""
**MAID** jumps by **+145 s on 14 January 2014** (paper: +2.5 min), drifts by
about one more second over 2014, and comes back to zero in February 2015
(paper: back to the initial state in late February 2015, after a repaired GPS
receiver was installed). Between 5 and 12 February 2015 the paper reports a
further +3.5 min: the total offset is then larger than the ±300 s
correlation, and those days are blank.

## 4 · Against the paper
"""

# %%
pd.DataFrame({
    "MSNoise": ["−1.05 s jump 2013-04-02; drift to +0.3 s by Oct 2013",
                "flat until mid-2014, +0.12 s by Nov 2014; −1 s excursion Feb–Mar 2015",
                "+0.05 s over 2014",
                "+145 s jump 2014-01-14; back to 0 on 2015-02-26"],
    "Hable et al. (2018)": ["~1 s jump at GPS sync; drift from May 2013",
                            "drift from late June 2014; 2.3 s jump Jan 2015",
                            "~0.5 ms/day from June 2014",
                            "+2.5 min Jan 2014; +3.5 min Feb 2015; back late Feb 2015"],
}, index=["SALA", "CBNM", "POSS", "MAID"])

# %% [markdown]
"""
The same failure happens wherever a GNSS receiver loses lock: a land station
is a reference only after this check. Ocean-bottom clocks of the same
experiment: MSNoise example `2012_RHUMRUM_Clock`.
"""
