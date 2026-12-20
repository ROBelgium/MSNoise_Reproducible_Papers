# ---
# jupyter:
#   nbsphinx:
#     execute: never
# ---

# %% [markdown]
"""
# The active layer in 18 bands: what survives band by band

Reproduces James, Knox, Abbott, Panning & Screaton (2019), JGR-ES 124,
1798–1816, doi:10.1029/2019JF005051, with MSNoise 2: dv/v in 18 bands
from 3 to 30 Hz, each 2-, 5- or 10-day stack measured against the adjacent
previous one (MSNoise least-squares reconstruction instead of the paper's
summation + drift correction), and a fixed winter reference.

EarthScope holds HHZ only from mid/late 2014 (README): with ZZ, only
R1B–R2B covers summer 2014 and R2B–R2C the freeze-back.

**Run first:** `project_paper.yaml`, e.g.
`python scripts/run_projects.py WORKDIR --only 2019_James_PokerFlat`,
then set `MRP_PROJECT_DIR` to the run folder.
"""

# %%
import os

import matplotlib.pyplot as plt
import numpy as np
import pandas as pd

from msnoise.project import MSNoiseProject

PROJECT_DIR = os.environ.get("MRP_PROJECT_DIR")
assert PROJECT_DIR, "Run project_paper.yaml first and set MRP_PROJECT_DIR"
project = MSNoiseProject.from_current(PROJECT_DIR)
os.chdir(project.project_dir)
plt.rcParams.update({"axes.grid": True, "grid.alpha": 0.3})

CENTRES = [3, 4, 5, 6, 7, 8, 9, 10, 11, 12, 13, 14, 15, 17, 19, 22, 25, 30]
MS = {1: ("2D", "1D"), 2: ("5D", "1D"), 3: ("10D", "1D")}
RESULTS = project.list("mwcs_dtt_dvv")


def series(fc, stack, ref, pair):
    """dv/v (%) and error of *pair* in the band centred on *fc* (Hz).

    *stack* 1/2/3 = 2/5/10 days; *ref* = stack for the matched adjacent
    reference (refstack_N), 4 for the fixed winter reference. MSNoise also
    computes the other stack x reference combinations: not used.
    """
    k = CENTRES.index(fc) + 1
    names = {f"filter_{k}", f"stack_{stack}", f"refstack_{ref}"}
    r = next(r for r in RESULTS if names <= set(r.lineage_names))
    ds = r.get_dvv_pairs("CC", "ZZ", MS[stack], pairs=pair)
    if ds is None or ds.sizes.get("pair", 0) == 0:
        return None, None
    out = [ds[v].isel(pair=0).to_series() for v in ("dvv", "err")]
    for s in out:
        s.index = pd.to_datetime(s.index)
    return out


# %% [markdown]
"""
## 1 · Thaw on R1B–R2B (5-day stacks)

The paper: up to −6 % in August/September 2014 at 12 and 15 Hz.
"""

# %%
fig, ax = plt.subplots(figsize=(9, 3.5))
for fc in (7, 8, 12, 15):
    v, e = series(fc, 2, 2, "R1B:R2B")
    ax.plot(v.index, v, label=f"{fc} Hz")
    ax.fill_between(v.index, v - e, v + e, alpha=0.15)
ax.axvspan(pd.Timestamp("2014-08-01"), pd.Timestamp("2014-09-30"), color="0.9", zorder=-1)
ax.set_ylim(-40, 40)
ax.set_ylabel("dv/v (%)")
ax.legend(ncol=4)
ax.set_title("R1B–R2B, 5-day stacks, adjacent references reconstructed (±1σ)")

# %% [markdown]
"""
## 2 · June → September, every band and stack length

A frequency-dependent cycle would change smoothly from band to band; here
neighbouring bands often disagree in sign, and the changes are of the order
of the errors.
"""

# %%
rows = []
for fc in CENTRES:
    for st in (1, 2, 3):
        v, e = series(fc, st, st, "R1B:R2B")
        if v is None:
            continue
        jun = v["2014-06-01":"2014-06-30"].median()
        sep = v["2014-09-01":"2014-09-30"].median()
        rows.append({"band_Hz": fc, "stack": MS[st][0], "sep_minus_jun": sep - jun,
                     "median_err": e["2014-05-01":"2014-11-30"].median()})
tab = pd.DataFrame(rows).pivot(index="band_Hz", columns="stack")
tab.round(1)

# %% [markdown]
"""
## 3 · Freeze-back on R2B–R2C: adjacent references vs fixed winter reference

Against the fixed reference (15 Dec 2014 – 31 Jan 2015) MWCS has no
September value in most bands (cycle skips), the reason the paper used
adjacent stacks.
"""

# %%
fig, axs = plt.subplots(1, 3, figsize=(11, 3.2), sharey=True)
for ax, fc in zip(axs, (7, 8, 13)):
    for ref, lab in ((2, "adjacent, reconstructed"), (4, "fixed winter reference")):
        v, _ = series(fc, 2, ref, "R2B:R2C")
        if v is not None:
            ax.plot(v.index, v, label=lab)
    ax.set_title(f"R2B–R2C, {fc} Hz, 5-day stacks")
    ax.tick_params(axis="x", rotation=30)
axs[0].set_ylabel("dv/v (%)")
axs[0].legend()
fig.tight_layout()
