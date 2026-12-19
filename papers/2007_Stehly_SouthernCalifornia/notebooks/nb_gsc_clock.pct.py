# ---
# jupyter:
#   nbsphinx:
#     execute: never
# ---

# %% [markdown]
"""
# A clock that drifted 2 seconds: Goldstone, 1992

Reproduces Stehly, Campillo & Shapiro (2007), GJI 171, 223–230,
doi:10.1111/j.1365-246X.2007.03492.x, with MSNoise.

Three Southern California broadband stations, 1991–1996: GSC (Goldstone),
PAS (Pasadena) and PFO (Piñon Flat). The paper measured the time shift of
each correlation against the mean: a shift common to the causal and acausal
sides is an instrument problem, not the Earth. It found that GSC was wrong
by 2.1–2.4 s in 1992, and again in 1994.

**Run first:** `project_paper.yaml`, e.g.
`python scripts/run_projects.py WORKDIR --only 2007_Stehly_SouthernCalifornia`,
then set `MRP_PROJECT_DIR` to the run folder.
"""

# %%
import os

import matplotlib.pyplot as plt
import numpy as np

from msnoise.project import MSNoiseProject

PROJECT_DIR = os.environ.get("MRP_PROJECT_DIR")   # folder of the run of project_paper.yaml
assert PROJECT_DIR, "Run project_paper.yaml first and set MRP_PROJECT_DIR"
project = MSNoiseProject.from_current(PROJECT_DIR)
os.chdir(project.project_dir)
r = project.list("stack")[0]
plt.rcParams.update({"axes.grid": True, "grid.alpha": 0.3})

# %% [markdown]
"""
## 1 · Every day of GSC

`get_clock_jumps` compares each daily correlation of GSC's two pairs with the
mean of all days (time-domain lag over the whole correlation). The sign is
that of GSC's clock: positive when GSC is late.
"""

# %%
j = r.get_clock_jumps("CI.GSC.--", components=("ZZ",), fmin=0.05, fmax=0.2,
                      threshold=0.3, max_lag=10.0, min_cc=0.3, window="full")
print("steps:", [(str(t)[:10], round(v, 2)) for t, v in j["jumps"]])

fig, ax = plt.subplots(figsize=(11, 3.8))
for c in j["daily"].columns:
    ax.plot(j["daily"].index, j["daily"][c], ".", ms=2, label=c.split("/")[0].replace(".--", ""))
ax.plot(j["median"].index, j["median"], "k.", ms=2, label="median")
ax.set(ylim=(-3, 3), ylabel="GSC clock (s)")
ax.legend(fontsize=8, ncol=3)
plt.show()

# %% [markdown]
"""
In spring 1992 GSC's clock runs away: from late March to early June it gains
about 25 ms per day, up to **+1.9–2.0 s**. After a gap in the data it is back
near zero in July. This is the
paper's 1992 peak (2.1–2.4 s). From 23 March to 1 April 1994 it jumps by
**+1.0 s** and back: the paper's smaller 1994 peak. `detect_steps` finds
the 1994 step; the 1992 episode is a ramp, not a step, so it is read from
the series.
"""

# %%
fig, ax = plt.subplots(figsize=(11, 3.5))
m = j["median"]["1992-03-01":"1992-07-15"]
ax.plot(m.index, m, "k.-", ms=3, lw=0.6)
ax.set(ylabel="GSC clock (s)", title="Spring 1992, day by day")
plt.show()

# %% [markdown]
"""
## 2 · The network view

`get_clock` measures every pair on 10-day stacks and inverts for each
station's clock, PAS held at zero. Only three stations: GSC and PFO are each
constrained by two pairs.
"""

# %%
clk = r.get_clock(components=["ZZ"], mov_stack=("10D", "5D"), fmin=0.05, fmax=0.2,
                  vmin=1.0, vmax=4.5, mode="lapse", reference=["CI.PAS"],
                  iterations=3, reference_qc=False)
d = clk["delta"]
fig, ax = plt.subplots(figsize=(11, 3.8))
for s in ("CI.GSC.--", "CI.PFO.--"):
    ax.plot(d.index, d[s], ".", ms=3, label=s.split(".")[1])
ax.set(ylim=(-1.5, 2.5), ylabel="clock vs PAS (s)")
ax.legend()
plt.show()

# %% [markdown]
"""
Same picture: the 1992 ramp and the 1994 step belong to GSC; PFO has none.
Early 1991 shows offsets of ±0.6 s on both, which the three-station network
cannot assign to one station (the paper reports slow offsets of about 0.6 s
for GSC and −0.2 s for PFO in 1991–1992).
"""
