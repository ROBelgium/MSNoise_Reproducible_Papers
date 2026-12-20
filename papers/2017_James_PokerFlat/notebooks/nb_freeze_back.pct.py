# ---
# jupyter:
#   nbsphinx:
#     execute: never
# ---

# %% [markdown]
"""
# Freezing the active layer: three ways to follow a large dv/v

Reproduces the method question of James, Knox, Abbott & Screaton (2017),
GRL 44, 4018–4026, doi:10.1002/2016GL072468, and the amplitudes of
James et al. (2019), JGR-ES, doi:10.1029/2019JF005051, with MSNoise.

Poker Flat, Alaska: posthole sensors buried in the active layer. When the
soil thaws or freezes, the velocity changes by several percent, and a
correlation measured against a fixed reference may cycle-skip. The papers
measured each 10-day stack against the previous one and summed the
measurements. Here the same measurements are summed, and also inverted by
MSNoise, and both are compared with a fixed reference.

**Run first:** `project_paper.yaml`, e.g.
`python scripts/run_projects.py WORKDIR --only 2017_James_PokerFlat`,
then set `MRP_PROJECT_DIR` to the run folder.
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
plt.rcParams.update({"axes.grid": True, "grid.alpha": 0.3})

MS = ("10D", "1D")


def result(method, filt, ref):
    """The dv/v result of one lineage (method: 'stretching_dvv' or 'mwcs_dtt_dvv')."""
    for r in project.list(method):
        if filt in r.lineage_names and ref in r.lineage_names:
            return r
    raise KeyError((method, filt, ref))


def pair_series(r, pair, var="dvv"):
    ds = r.get_dvv_pairs("CC", "ZZ", MS, pairs=pair)
    s = ds[var].isel(pair=0).to_series()
    s.index = pd.to_datetime(s.index)
    return s


# %% [markdown]
"""
## 1 · The measurements

`refstack_4` is the papers' reference: the single 10-day stack that ends 10
days before the current one (`ref_begin = ref_end = "-10D"`). Its files hold
the relative measurement `dvv_relative` (current stack vs that one) and the
MSNoise reconstruction `dvv`. `refstack_1` is a fixed winter reference.
"""

# %%
PAIR, FILT = "R2B:R2C", "filter_2"          # 5-10 Hz, the longest clean series
fixed = {m: pair_series(result(m, FILT, "refstack_1"), PAIR)
         for m in ("stretching_dvv", "mwcs_dtt_dvv")}
rel = {m: pair_series(result(m, FILT, "refstack_4"), PAIR, "dvv_relative")
       for m in ("stretching_dvv", "mwcs_dtt_dvv")}
rec = {m: pair_series(result(m, FILT, "refstack_4"), PAIR)
       for m in ("stretching_dvv", "mwcs_dtt_dvv")}
print(rel["stretching_dvv"].dropna().describe().round(2))

# %% [markdown]
"""
## 2 · Summing (the papers) and inverting (MSNoise)

James et al.: δv/v(N) = (1/M) Σ m_i, M = 10 days, then a linear correction so
that the series matches the fixed reference at two dates. MSNoise solves
the least-squares problem of all measurements at once (and links across the
rows whose reference is missing). Both are levelled on the fixed reference in
the anchor window.
"""

# %%
# anchor windows of the linear drift correction (first one also levels the
# curves). The fixed-reference MWCS has a gap from 25 Jan and cycle-skips from
# 10 Feb 2015, so its anchors are earlier.
ANCH = {"stretching_dvv": (("2014-12-15", "2015-01-31"), ("2015-02-15", "2015-03-02")),
        "mwcs_dtt_dvv": (("2014-11-04", "2014-11-20"), ("2015-01-10", "2015-01-25"))}
END = {"stretching_dvv": "2015-03-10", "mwcs_dtt_dvv": "2015-01-31"}


def accumulate(m, M=10):
    m = m.asfreq("1D")
    return (m.fillna(0).cumsum() / M).where(m.notna())


def level(s, ref, a):
    return s + (ref[a[0]:a[1]].mean() - s[a[0]:a[1]].mean())


def drift_correct(x, ref, anchors):
    t = [pd.Timestamp(a[0]) + (pd.Timestamp(a[1]) - pd.Timestamp(a[0])) / 2 for a in anchors]
    d = [ref[a[0]:a[1]].mean() - x[a[0]:a[1]].mean() for a in anchors]
    tt = np.asarray((x.index - t[0]).total_seconds()) / (t[1] - t[0]).total_seconds()
    return x + d[0] + (d[1] - d[0]) * tt


fig, axes = plt.subplots(1, 2, figsize=(13, 4), sharey=True)
for ax, m in zip(axes, ("stretching_dvv", "mwcs_dtt_dvv")):
    acc = accumulate(rel[m])
    ax.plot(fixed[m].index, fixed[m], "k", lw=1.8, label="fixed reference")
    ax.plot(acc.index, level(acc, fixed[m], ANCH[m][0]), color="C3", alpha=0.5, label="sum of adjacent / M")
    ax.plot(acc.index, drift_correct(acc, fixed[m], ANCH[m]), "--", color="C3", label="+ linear drift correction")
    ax.plot(rec[m].index, level(rec[m], fixed[m], ANCH[m][0]), color="C0", lw=1.5, label="MSNoise reconstruction")
    ax.set_title(f"{PAIR}, 5–10 Hz, {m.split('_')[0]}")
    ax.set_ylim(-15, 15)
axes[0].set_ylabel("dv/v (%)")
axes[0].legend(fontsize=8)
plt.show()

# %% [markdown]
"""
## 3 · How large is the seasonal change?
"""

# %%
def rng(s, end):
    s = s[:end].dropna()
    return s.quantile(0.98) - s.quantile(0.02)


for m in ("stretching_dvv", "mwcs_dtt_dvv"):
    acc = accumulate(rel[m])
    e = END[m]
    print(f"{m:16s} (to {e}) fixed {rng(fixed[m], e):5.1f} %   sum {rng(acc, e):5.1f} %   "
          f"sum+drift {rng(drift_correct(acc, fixed[m], ANCH[m]), e):5.1f} %   "
          f"MSNoise {rng(rec[m], e):5.1f} %")

# %% [markdown]
"""
About 9–13 % from September 2014 to the end of winter with every method, consistent
with the +3 % / −8 % of James et al. (2019). Summing the adjacent
measurements does not inflate the amplitude here; it needs the drift
correction to get the level right, the inversion does not.

## 4 · The paper band, 13–17 Hz

At 13–17 Hz the fixed reference cycle-skips in MWCS (1 s windows), as the
2017 paper found. The paper pair CE1:R2C has no 2014 data in the archive;
R1B–R2B covers the 2014 thaw (with a November reference, `refstack_3`).
"""

# %%
fig, ax = plt.subplots(figsize=(11, 3.8))
for m, c in (("stretching_dvv", "k"), ("mwcs_dtt_dvv", "C1")):
    f = pair_series(result(m, "filter_1", "refstack_3"), "R1B:R2B")
    r4 = pair_series(result(m, "filter_1", "refstack_4"), "R1B:R2B")
    ax.plot(f.index, f, color=c, lw=1.5, label=f"{m.split('_')[0]}, fixed (Nov 2014)")
    ax.plot(r4.index, level(r4, f, ("2014-05-20", "2014-06-05")), ":", color=c,
            label=f"{m.split('_')[0]}, MSNoise reconstruction")
ax.set(ylim=(-15, 15), ylabel="dv/v (%)", title="R1B–R2B, 13–17 Hz")
ax.legend(fontsize=8)
plt.show()
