"""Figures of the Vatnajökull source-location case study.

Reads the location results written by ``notebooks/nb_sources.pct.py``
(``loc_<mode>_<band>.nc`` in ``$MRP_LOC_DIR``) and draws:

- ``vatna_track.png``: daily peak latitude/longitude per band, eruption shaded;
- ``vatna_maps.png``: mean maps per band, eruption period vs. summer 2015;
- ``vatna_density.png``: density of daily peaks during the eruption.
"""
import os

import matplotlib.pyplot as plt
import numpy as np
import pandas as pd
import xarray as xr

LOC = os.environ.get("MRP_LOC_DIR", ".")
OUT = os.path.dirname(os.path.abspath(__file__))
BANDS = ["0.5-1", "1-4", "4-8"]
ERUPTION = ("2014-08-31", "2015-02-27")          # Holuhraun eruption
DYKE = ("2014-08-16", "2014-08-31")              # dyke propagation
FEATURES = {                                     # approximate, for orientation
    "Holuhraun": (-16.83, 64.87),
    "Bárðarbunga": (-17.53, 64.64),
    "Grímsvötn": (-17.33, 64.42),
}


def load(mode, band):
    return xr.open_dataset(os.path.join(LOC, f"loc_{mode}_{band}.nc"))


def stations(ax, ds):
    ax.plot(ds.station_X, ds.station_Y, "v", color="k", mec="w", ms=6)


def features(ax):
    for name, (lo, la) in FEATURES.items():
        ax.plot(lo, la, "*", color="w", mec="k", ms=11)
        ax.annotate(name, (lo, la), xytext=(4, 4), textcoords="offset points", fontsize=7)


def fig_track():
    fig, axs = plt.subplots(2, 1, sharex=True, figsize=(10, 5.5))
    for band, c in zip(BANDS, ["C0", "C1", "C2"]):
        ds = load("abs", band)
        ok = ~ds.edge.values.astype(bool)
        t = pd.to_datetime(ds.times.values)
        axs[0].plot(t[ok], ds.peak_lat.values[ok], ".", ms=3, color=c, label=f"{band} Hz")
        axs[1].plot(t[ok], ds.peak_lon.values[ok], ".", ms=3, color=c)
    for ax in axs:
        ax.axvspan(*pd.to_datetime(ERUPTION), color="0.85", zorder=0)
        ax.axvspan(*pd.to_datetime(DYKE), color="mistyrose", zorder=0)
    axs[0].axhline(FEATURES["Holuhraun"][1], color="k", lw=0.6, ls="--")
    axs[1].axhline(FEATURES["Holuhraun"][0], color="k", lw=0.6, ls="--")
    axs[0].set_ylabel("peak latitude (°N)")
    axs[1].set_ylabel("peak longitude (°E)")
    axs[0].legend(markerscale=3, fontsize=8, loc="lower left")
    axs[0].set_title("Daily peaks (|CCF| ±1 s, sum, edge peaks removed); grey: Holuhraun "
                     "eruption, pink: dyke; dashed: eruption site", fontsize=9)
    fig.tight_layout()
    fig.savefig(os.path.join(OUT, "vatna_track.png"), dpi=150)


def fig_maps():
    periods = {"eruption 2014-09-01 – 2015-02-27": ("2014-09-01", "2015-02-27"),
               "summer 2015 (06-01 – 09-30)": ("2015-06-01", "2015-09-30")}
    fig, axs = plt.subplots(2, 3, figsize=(13, 8), sharex=True, sharey=True)
    for j, band in enumerate(BANDS):
        ds = load("abs", band)
        for i, (lab, (a, b)) in enumerate(periods.items()):
            m = ds["map"].sel(times=slice(a, b)).mean("times")
            ax = axs[i, j]
            im = ax.pcolormesh(ds.lon, ds.lat, m, shading="auto", cmap="viridis")
            stations(ax, ds)
            features(ax)
            ax.set_title(f"{band} Hz, {lab}", fontsize=8)
            plt.colorbar(im, ax=ax, shrink=0.8)
    for ax in axs[:, 0]:
        ax.set_ylabel("latitude (°N)")
    for ax in axs[-1]:
        ax.set_xlabel("longitude (°E)")
    fig.suptitle("Mean daily maps, Z7, ZZ, constant velocity (1.89 km/s at 0.5–1 Hz, "
                 "2.79 km/s above)", fontsize=10)
    fig.tight_layout()
    fig.savefig(os.path.join(OUT, "vatna_maps.png"), dpi=100)


def fig_density():
    fig, axs = plt.subplots(1, 3, figsize=(13, 4.5), sharey=True)
    for ax, band in zip(axs, BANDS):
        ds = load("prod", band).sel(times=slice(*ERUPTION))
        ok = ~ds.edge.values.astype(bool)
        lon, lat = ds.lon.values, ds.lat.values
        ax.hist2d(ds.peak_lon.values[ok], ds.peak_lat.values[ok],
                  bins=[np.linspace(lon.min(), lon.max(), 80),
                        np.linspace(lat.min(), lat.max(), 60)], cmap="magma_r", cmin=1)
        stations(ax, ds)
        features(ax)
        ax.set_title(f"{band} Hz: {int(ok.sum())} daily peaks (product), eruption", fontsize=9)
        ax.set_xlabel("longitude (°E)")
    axs[0].set_ylabel("latitude (°N)")
    fig.tight_layout()
    fig.savefig(os.path.join(OUT, "vatna_density.png"), dpi=130)


if __name__ == "__main__":
    fig_track()
    fig_maps()
    fig_density()
