# ---
# jupyter:
#   nbsphinx:
#     execute: never
# ---

# %% [markdown]
"""
# Vatnajökull 2014–2015: locating noise sources from daily CCFs

Case study of `MSNoiseResult.locate` (2-D back-projection of moving-stack
CCFs) on the Cambridge Z7 network, May 2014 – October 2015: the
Bárðarbunga dyke and the Holuhraun eruption (Aug 2014 – Feb 2015), and the
sources outside the eruption.

The method follows Nowé et al. (2021), Volcanica 4(2),
doi:10.30909/vol.04.02.135147: daily CCFs, bands 0.5–1, 1–4 and 4–8 Hz,
|CCF| summed ±1 s around the predicted lag and stacked over pairs (after
Ballmer et al. 2013), constant velocities 1.89 km/s (0.5–1 Hz) and
2.79 km/s (above). It is not a reproduction of that paper: its IMO (VI)
stations are not on FDSN.

**Run first:** `project_recommended.yaml`, e.g.
`python scripts/run_projects.py WORKDIR --only 2014_Vatnajokull_SourceLocation`,
then set `MRP_RUN_DIR` to the run folder. Outputs go to `MRP_LOC_DIR`
(default: `<run>/locate`), read by `figures/make_figures.py`.
"""

# %%
import os

import numpy as np
import pandas as pd

from msnoise.project import MSNoiseProject
from msnoise.results import MSNoiseResult

RUN = os.environ.get("MRP_RUN_DIR")
assert RUN, "Run the project and set MRP_RUN_DIR"
project = MSNoiseProject.from_current(RUN)
os.chdir(project.project_dir)
LOC = os.environ.get("MRP_LOC_DIR", os.path.join(project.project_dir, "locate"))
os.makedirs(LOC, exist_ok=True)

VELOCITY = {"0.5-1": 1890.0, "1-4": 2790.0, "4-8": 2790.0}
GRID = dict(dx=2000.0, extent=(-120e3, 120e3, -130e3, 80e3))   # m, around the network centre

# %% [markdown]
"""
## Locate every day, every band

Two combinations per band:
- `abs`: Nowé et al. / Ballmer et al. (|CCF|, ±1 s, mean over pairs);
- `prod`: envelopes (smoothed over 1/fmin), product of pair likelihoods
  with a floor of 0.05 (after Li & Gudmundsson 2020), giving a probability map
  and 68 % / 95 % regions per day.
"""

# %%
for k in (1, 2, 3):
    r = MSNoiseResult.from_names(project.db, ["preprocess_1", "cc_1", f"filter_{k}", "stack_1"])
    f = r.params.filter
    band = f"{f.freqmin:g}-{f.freqmax:g}"
    v = VELOCITY[band]
    ds = r.locate("ZZ", ("1D", "1D"), velocity=v, kind="abs", halfwidth=1.0, smooth=0.0, **GRID)
    ds.to_netcdf(os.path.join(LOC, f"loc_abs_{band}.nc"))
    ds2 = r.locate("ZZ", ("1D", "1D"), velocity=v, mode="product", **GRID)
    ds2.to_netcdf(os.path.join(LOC, f"loc_prod_{band}.nc"))
    print(band, ds.sizes["times"], "days")

# %% [markdown]
"""
## Monthly medians of the daily peaks

During the eruption the peaks of all bands sit on the eruption site; before
and after, they scatter or sit on the grid edge (distant sources).
"""

# %%
import xarray as xr

rows = []
for band in VELOCITY:
    ds = xr.open_dataset(os.path.join(LOC, f"loc_abs_{band}.nc"))
    df = ds[["peak_lon", "peak_lat", "contrast", "edge", "n_pairs"]].to_dataframe()
    df = df[~df.edge.astype(bool)]
    m = df.resample("MS").median(numeric_only=True)
    m["band"] = band
    rows.append(m)
summary = pd.concat(rows)
print(summary.round(3).to_string())

# %% [markdown]
"""
## Eruption period: mean position and scatter
"""

# %%
for band in VELOCITY:
    for mode in ("abs", "prod"):
        ds = xr.open_dataset(os.path.join(LOC, f"loc_{mode}_{band}.nc"))
        d = ds.sel(times=slice("2014-09-01", "2015-02-27"))
        ok = ~d.edge.values.astype(bool)
        lo, la = d.peak_lon.values[ok], d.peak_lat.values[ok]
        dx = (lo - np.median(lo)) * 111.2 * np.cos(np.radians(np.median(la)))
        dy = (la - np.median(la)) * 111.2
        r68 = np.percentile(np.hypot(dx, dy), 68)
        print(f"{band:6s} {mode:4s} median {np.median(la):.3f} N {np.median(lo):.3f} E, "
              f"68 % of days within {r68:.1f} km ({ok.sum()} days)")
