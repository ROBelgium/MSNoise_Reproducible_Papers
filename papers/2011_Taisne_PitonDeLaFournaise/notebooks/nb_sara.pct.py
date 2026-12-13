# ---
# jupyter:
#   nbsphinx:
#     execute: never
# ---

# %% [markdown]
"""
# SARA — the 2 January 2010 dike intrusion (Figures 2, 3 and 4)

Reproduces Taisne, Brenguier, Shapiro & Ferrazzini (2011), GRL 38, L04304,
doi:10.1029/2010GL046068, with the MSNoise ``amplitude`` step.

Paper, section 3: ground velocity (response removed), 5–15 Hz, envelope =
|analytic signal|, median of 1000 samples (10 s) = seismic intensity *I*
(``project_paper.yaml``: ``amp_envelope_rate = 0.1``, ``amp_envelope_agg =
median``); then a sliding median of Δt = 5 min (here, in pandas). Ratios are
shown only where both intensities are at least twice the background before the
swarm. Swarm onset 07:54, eruption 10:25 (UTC).

**Run first:** `project_paper.yaml`, e.g.
`python scripts/run_projects.py WORKDIR --only 2011_Taisne_PitonDeLaFournaise`,
then set `PROJECT_DIR` (or the environment variable `MRP_PROJECT_DIR`). No
result bundle yet.

**Difference with the paper:** the paper corrects site effects with coda
amplification factors (Aki & Ferrazzini 2000). They are not published; the
site terms here (``SITE``) are either the median intensity of each station
during the first phase of the swarm (07:54–08:45: the paper finds ratios close
to 1 then, the source being deep below the summit), or that of the quiet day
before (noise).
"""

# %%
import itertools
import os

import matplotlib.dates as mdates
import matplotlib.pyplot as plt
import numpy as np
import pandas as pd

from msnoise.project import MSNoiseProject

PROJECT_DIR = os.environ.get("MRP_PROJECT_DIR")   # folder of the run of project_paper.yaml
BAND = "5-15"
DAY = "2010-01-02"
DT = "5min"                                       # Δt of the sliding median
SWARM, ERUPTION = pd.Timestamp(f"{DAY}T07:54"), pd.Timestamp(f"{DAY}T10:25")
VIEW = (pd.Timestamp(f"{DAY}T07:30"), pd.Timestamp(f"{DAY}T11:00"))
BACKGROUND = (pd.Timestamp(f"{DAY}T06:30"), pd.Timestamp(f"{DAY}T07:50"))
SITE = "swarm"                                    # "swarm" (07:54–08:45) or "noise" (2010-01-01)
FISSURE = (366.0, 7650.0)                         # UTM 40S km, Figure 4 (black stars)

assert PROJECT_DIR, "Run project_paper.yaml first and set PROJECT_DIR"
project = MSNoiseProject.from_current(PROJECT_DIR)   # a run folder (db.ini)
os.chdir(project.project_dir)   # the output folder is relative to the project
r = project.list("amplitude")[0]
seeds = sorted(r.get_envelope().keys())
name = {s: s.split(".")[1] for s in seeds}

# seismic intensity I (10-s medians), then the Δt sliding median
I10 = pd.DataFrame({name[s]: r.get_envelope(s, DAY, DAY, BAND)["ENV"].to_series()
                    for s in seeds})
I = I10.rolling(DT, center=True).median()
bg = I.loc[BACKGROUND[0]:BACKGROUND[1]].median()
if SITE == "swarm":
    site = I.loc[SWARM:SWARM + pd.Timedelta("51min")].median()
else:
    site = pd.Series({name[s]: float(r.get_rsam(s, BAND, "2010-01-01", "2010-01-01",
                                                window=None).median()) for s in seeds})
site = site / np.exp(np.log(site).mean())          # geometric mean 1
Ic = I / site                                      # site-corrected intensities
ok = I.ge(2 * bg)                                  # at least twice the background


def ratio(a, b):
    """I_a / I_b, site-corrected, where both are above twice the background."""
    return (Ic[a] / Ic[b]).where(ok[a] & ok[b])


def frame(ax):
    for t in (SWARM, ERUPTION):
        ax.axvline(t, color="k", ls="--", lw=0.8)
    ax.set_xlim(*VIEW)
    ax.xaxis.set_major_formatter(mdates.DateFormatter("%H:%M"))


print("site terms:", site.round(2).to_dict())

# %% [markdown]
"""
## Figure 2 — intensities of UV05 and FLR and their ratio
"""

# %%
fig, axes = plt.subplots(3, 1, figsize=(8, 8), sharex=True)
for ax, sta in zip(axes[:2], ("UV05", "FLR")):
    ax.plot(I.index, I[sta] * 1e6, "k", lw=0.8)
    ax.set(ylabel=f"$I^{{{DT}}}_{{{sta}}}$ [×10⁻⁶ m/s]", ylim=(0, None))
    frame(ax)
axes[2].plot(I.index, ratio("UV05", "FLR"), "k", lw=0.8)
axes[2].axhline(1, color="k", ls=":", lw=0.8)
axes[2].set(ylabel="UV05 / FLR", ylim=(0, 10))
frame(axes[2])
fig.tight_layout(); plt.show()

# %% [markdown]
"""
## Figure 3a — intensity ratios of five station pairs

Paper: ratios close to 1 with no significant change from 07:54 to 09:00 (the
magma has not moved yet), strong changes from 09:00 to 10:25 (fast migration
in the shallow edifice), an arrest around 10:00 and a slope change at 10:09.
"""

# %%
PAIRS = [("UV05", "FLR"), ("UV05", "FJS"), ("UV05", "UV12"), ("UV11", "FLR"), ("UV11", "FJS")]
fig, ax = plt.subplots(figsize=(8, 3.5))
for a, b in PAIRS:
    ax.plot(I.index, ratio(a, b), lw=1, label=f"{a}/{b}")
ax.axhline(1, color="k", ls=":", lw=0.8)
ax.set(ylabel=f"$I^{{{DT}}}_1 / I^{{{DT}}}_2$", ylim=(0, 10))
ax.legend(fontsize=8, ncol=3)
frame(ax); fig.tight_layout(); plt.show()

# %% [markdown]
r"""
## Figure 3b — UV05/FLR against a source rising at constant speed

Equation (3): $I_i/I_j = (r_j/r_i)^n \exp[-B(r_i - r_j)]$, $B = \pi f/(Q\beta)$,
body waves ($n = 1$), $f$ = 10 Hz, β = 1 km/s; the source rises beneath the
fissure from sea level at 07:54 to 2500 m at 10:25.
"""


# %%
def utm40s(lon, lat):
    """UTM zone 40 south (WGS84) in km."""
    a, f, k0 = 6378.137, 1 / 298.257223563, 0.9996
    e2 = f * (2 - f)
    ep2 = e2 / (1 - e2)
    lat, lon0 = np.radians(lat), np.radians(57.0)
    n_ = a / np.sqrt(1 - e2 * np.sin(lat) ** 2)
    t, c = np.tan(lat) ** 2, ep2 * np.cos(lat) ** 2
    A = np.cos(lat) * (np.radians(lon) - lon0)
    m = a * ((1 - e2 / 4 - 3 * e2 ** 2 / 64 - 5 * e2 ** 3 / 256) * lat
             - (3 * e2 / 8 + 3 * e2 ** 2 / 32 + 45 * e2 ** 3 / 1024) * np.sin(2 * lat)
             + (15 * e2 ** 2 / 256 + 45 * e2 ** 3 / 1024) * np.sin(4 * lat)
             - (35 * e2 ** 3 / 3072) * np.sin(6 * lat))
    x = 500 + k0 * n_ * (A + (1 - t + c) * A ** 3 / 6
                         + (5 - 18 * t + t ** 2 + 72 * c - 58 * ep2) * A ** 5 / 120)
    y = 10000 + k0 * (m + n_ * np.tan(lat) * (
        A ** 2 / 2 + (5 - t + 9 * c + 4 * c ** 2) * A ** 4 / 24
        + (61 - 58 * t + t ** 2 + 600 * c - 330 * ep2) * A ** 6 / 720))
    return x, y


xyz = {}
for s in project.get_stations():
    x, y = utm40s(s.X, s.Y)
    xyz[s.sta] = np.array([x, y, s.altitude / 1000])
print({k: v.round(2).tolist() for k, v in xyz.items()})


def theo(src, a, b, Q, n=1, f=10.0, beta=1.0):
    """Equation (3) for sources *src* (..., 3) in km."""
    ra = np.linalg.norm(src - xyz[a], axis=-1)
    rb = np.linalg.norm(src - xyz[b], axis=-1)
    B = np.pi * f / (Q * beta)
    return (rb / ra) ** n * np.exp(-B * (ra - rb))


tt = pd.date_range(SWARM, ERUPTION, freq="1min")
zz = np.linspace(0, 2.5, len(tt))
src = np.column_stack([np.full(len(tt), FISSURE[0]), np.full(len(tt), FISSURE[1]), zz])
fig, ax = plt.subplots(figsize=(8, 3.5))
ax.plot(I.index, ratio("UV05", "FLR"), "k", lw=1.2, label="observed")
for Q in (25, 50, 100, 200, 1000):
    ax.plot(tt, theo(src, "UV05", "FLR", Q), lw=1, label=f"Q = {Q}")
ax.axhline(1, color="k", ls=":", lw=0.8)
ax.set(ylabel="UV05 / FLR", ylim=(0, 10))
ax.legend(fontsize=8, ncol=3)
frame(ax); fig.tight_layout(); plt.show()

# %% [markdown]
"""
## Figure 4 — grid search of the source position

All 28 pairs; grid of the paper (Easting 362–370 km, Northing 7647–7653 km
every 100 m, height −0.5 to 2.5 km every 50 m); n = 1, Q = 170, f = 10 Hz,
β = 1 km/s; misfit of equation (5) on the ratios, every minute. Grey: extent
of the nodes with a misfit within 10 % of the minimum.
"""

# %%
E = np.arange(362.0, 370.0001, 0.1)
N = np.arange(7647.0, 7653.0001, 0.1)
Z = np.arange(-0.5, 2.5001, 0.05)
G = np.stack(np.meshgrid(E, N, Z, indexing="ij"), axis=-1).reshape(-1, 3)
pairs = list(itertools.combinations(sorted(xyz), 2))
calc = np.stack([theo(G, a, b, 170) for a, b in pairs], axis=1).astype(np.float32)

times = pd.date_range(*VIEW, freq="1min")
meas = np.stack([ratio(a, b).reindex(times, method="nearest").values for a, b in pairs],
                axis=1)
best = np.full((len(times), 3), np.nan)
lo, hi = best.copy(), best.copy()
for k, row in enumerate(meas):
    m = np.isfinite(row)
    if m.sum() < 3:
        continue
    chi = np.sqrt(((calc[:, m] - row[m]) ** 2).sum(axis=1))
    i0 = int(np.argmin(chi))
    near = G[chi <= 1.1 * chi[i0]]
    best[k], lo[k], hi[k] = G[i0], near.min(axis=0), near.max(axis=0)

fig, axes = plt.subplots(3, 1, figsize=(8, 8), sharex=True)
for ax, j, lab in zip(axes, (2, 0, 1), ("Height a.s.l. (km)", "Easting (km)", "Northing (km)")):
    ax.plot(times, lo[:, j], color="0.6", lw=0.8)
    ax.plot(times, hi[:, j], color="0.6", lw=0.8)
    ax.plot(times, best[:, j], "k.", ms=3)
    ax.set(ylabel=lab)
    frame(ax)
axes[1].plot(ERUPTION + pd.Timedelta("30min"), FISSURE[0], "k*", ms=10)
axes[2].plot(ERUPTION + pd.Timedelta("30min"), FISSURE[1], "k*", ms=10)
fig.tight_layout(); plt.show()

# %% [markdown]
"""
## Notes

- Swarm and eruption times: the 5–15 Hz intensities rise at about 07:55 and
  the tremor starts at about 10:20 UTC here, as in the paper (07:54, 10:25).
- The site terms are the main difference: with ``SITE = "swarm"`` the ratios
  are 1 on average over 07:54–08:45 by construction (the paper's coda
  correction gives that independently); ``SITE = "noise"`` uses the quiet day.
- A possible MSNoise step after this one: the grid search, stored per time step
  under ``amplitude_1/sara_1/``.
"""
