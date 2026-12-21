"""Daily 1-4 Hz maps: a series of key days (vatna_series.png) and an animated GIF
(vatna_daily.gif, sum vs product, dyke days then every 28 days).

Reads ``loc_abs_1-4.nc`` and ``loc_prod_1-4.nc`` from ``$MRP_LOC_DIR``; 12 colours to stay
under the repository size limit (300 kB).
"""
import io, os, sys, numpy as np, xarray as xr, pandas as pd, matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
from PIL import Image
FEAT = {"Holuhraun": (-16.83, 64.87), "Bárðarbunga": (-17.53, 64.64)}
LOC = os.environ.get("MRP_LOC_DIR", ".")
OUT = os.path.dirname(os.path.abspath(__file__))
out = os.path.join(OUT, "vatna_daily.gif")
A = xr.open_dataset(os.path.join(LOC, "loc_abs_1-4.nc")); P = xr.open_dataset(os.path.join(LOC, "loc_prod_1-4.nc"))
days = list(pd.date_range("2014-08-14", "2014-09-03")) + list(pd.date_range("2014-09-17", "2015-03-31", freq="28D"))
def norm(m):
    lo, hi = np.nanpercentile(m, 2), np.nanmax(m); return (m - lo) / (hi - lo + 1e-12)
frames = []
for d in days:
    t = np.datetime64(d, "ns")
    fig, axs = plt.subplots(1, 2, figsize=(6.4, 2.9), sharey=True)
    for ax, ds, lab in ((axs[0], A, "sum (Ballmer)"), (axs[1], P, "product (Li & Gudmundsson)")):
        m = ds["map"].sel(times=t, method="nearest").values
        z = norm(m) if ds is A else np.log10(m + 1e-30)
        ax.pcolormesh(ds.lon, ds.lat, z, shading="auto", cmap="viridis",
                      vmin=0 if ds is A else -8, vmax=1 if ds is A else -1, rasterized=True)
        r = ds.sel(times=t, method="nearest")
        ax.plot(ds.station_X, ds.station_Y, "v", color="w", mec="k", ms=3)
        for lo, la in FEAT.values():
            ax.plot(lo, la, "*", color="r", mec="w", ms=7)
        ax.plot(float(r.peak_lon), float(r.peak_lat), "+", color="r", ms=9, mew=1.5)
        ax.set_xlim(-18.6, -15.0); ax.set_ylim(63.8, 65.25); ax.set_title(lab, fontsize=7)
        ax.tick_params(labelsize=6)
    s = str(d)[:10]
    ph = "dyke" if "2014-08-16" <= s < "2014-08-31" else "eruption" if "2014-08-31" <= s <= "2015-02-27" else ""
    fig.suptitle(f"1–4 Hz, {s} {ph}", fontsize=8)
    fig.tight_layout()
    b = io.BytesIO(); fig.savefig(b, dpi=88); plt.close(fig)
    frames.append(Image.open(b).convert("RGB"))
pal = frames[len(frames)//2].quantize(colors=12)
fr = [f.quantize(palette=pal, dither=Image.Dither.NONE) for f in frames]
dur = [250 if i < 21 else 500 for i in range(len(fr))]
fr[0].save(out, save_all=True, append_images=fr[1:], duration=dur, loop=0, optimize=True)


# Series of key days: sum (rows 1, 3) and product (rows 2, 4)
FEAT3 = dict(FEAT, **{"Grímsvötn": (-17.33, 64.42)})
band = "1-4"


def _deco(ax, ds):
    ax.plot(ds.station_X, ds.station_Y, "v", color="w", mec="k", ms=4)
    for lo, la in FEAT3.values():
        ax.plot(lo, la, "*", color="r", mec="w", ms=9)
    ax.set_xlim(-18.6, -15.0); ax.set_ylim(63.8, 65.25)


# 1) series of key days
days = ["2014-08-10", "2014-08-17", "2014-08-19", "2014-08-22", "2014-08-25", "2014-08-27",
        "2014-08-29", "2014-09-05", "2014-10-14", "2014-12-15", "2015-02-15", "2015-03-20"]
fig, axs = plt.subplots(4, 6, figsize=(17, 10.5), sharex=True, sharey=True)
for k, d in enumerate(days):
    for row, (ds, lab) in enumerate(((A, "Ballmer |CCF| sum"), (P, "Li & Gudmundsson product"))):
        ax = axs[(k // 6) * 2 + row, k % 6]
        m = ds["map"].sel(times=np.datetime64(d, "ns"), method="nearest")
        ax.pcolormesh(ds.lon, ds.lat, norm(m) if row == 0 else np.log10(m + 1e-30),
                      shading="auto", cmap="viridis", vmin=0 if row == 0 else -8, vmax=1 if row == 0 else np.log10(float(m.max())))
        r = ds.sel(times=m.times)
        ax.plot(float(r.peak_lon), float(r.peak_lat), "+", color="r", ms=12, mew=2)
        _deco(ax, ds)
        ax.set_title(f"{str(m.times.values)[:10]} {'sum' if row == 0 else 'product (log)'}", fontsize=8)
fig.suptitle(f"Daily maps, {band} Hz, Z7 ZZ (time = end of the 1-day stack). Rows 1/3: Ballmer-style |CCF| ±1 s mean; "
             "rows 2/4: product of pair likelihoods (log10 probability). Red stars: Holuhraun, Bárðarbunga, Grímsvötn", fontsize=10)
fig.tight_layout()
fig.savefig(os.path.join(OUT, "vatna_series.png"), dpi=80)
plt.close(fig)
Image.open(os.path.join(OUT, "vatna_series.png")).convert("RGB").quantize(colors=64).save(os.path.join(OUT, "vatna_series.png"), optimize=True)

