"""Figures of the README: stations, paper vs MSNoise defaults, clock check.

Run both projects first, then:
    MRP_PAPER_DIR=... MRP_REC_DIR=... python make_figures.py
"""
import os
import pickle

import matplotlib
import numpy as np
import pandas as pd
import xarray as xr

matplotlib.use("Agg")
import matplotlib.dates as mdates  # noqa: E402
import matplotlib.pyplot as plt  # noqa: E402

PAPER = os.environ["MRP_PAPER_DIR"]
REC = os.environ["MRP_REC_DIR"]
OUT = os.path.dirname(os.path.abspath(__file__))
STA = {"AXAS1": (45.933555, -129.999235), "AXAS2": (45.933782, -130.014094),
       "AXEC1": (45.949577, -129.979700), "AXEC3": (45.936070, -129.978545),
       "AXID1": (45.925720, -129.978031)}
MWCS = ("{p}/OUTPUT/preprocess_1/cc_1/filter_{k}/stack_1/refstack_1/mwcs_{k}/"
        "mwcs_dtt_{k}/mwcs_dtt_dvv_{k}/_output/14D_1D/dvv_CC_ZZ.nc")
WCT = (f"{REC}/OUTPUT/preprocess_1/cc_1/filter_4/stack_1/refstack_1/wavelet_1/"
       "wavelet_dtt_1/wavelet_dtt_dvv_1/_output/14D_1D/dvv_pairs_CC_ZZ.nc")
plt.rcParams.update({"font.size": 9, "axes.spines.top": False,
                     "axes.spines.right": False})


def ser(da):
    s = da.to_series()
    s.index = pd.to_datetime(s.index)
    return s


# --- stations (local km around the caldera centre)
lat0, lon0 = 45.937, -129.99
fig, ax = plt.subplots(figsize=(4.2, 3.6), constrained_layout=True)
xy = {s: ((lo - lon0) * 111.2 * np.cos(np.radians(lat0)), (la - lat0) * 111.2)
      for s, (la, lo) in STA.items()}
for i, a in enumerate(xy):
    for b in list(xy)[i + 1:]:
        ax.plot([xy[a][0], xy[b][0]], [xy[a][1], xy[b][1]], color="0.85", lw=0.8)
for s, (x, y) in xy.items():
    ax.plot(x, y, "v", color="#1b6ca8", ms=9)
    ax.annotate(s, (x, y), xytext=(5, 4), textcoords="offset points", fontsize=8)
ax.set_aspect("equal")
ax.set_xlabel("km east")
ax.set_ylabel("km north")
ax.set_title("OO, Axial caldera: 5 cabled OBS, 10 pairs", loc="left", fontsize=9)
fig.savefig(f"{OUT}/stations.png", dpi=110)
plt.close(fig)

# --- paper settings vs MSNoise defaults
fig, axs = plt.subplots(3, 1, figsize=(9, 7.5), sharex=True, constrained_layout=True,
                        gridspec_kw={"height_ratios": [3, 3, 1.4]})
cols = {PAPER: "#d1495b", REC: "#1b6ca8"}
labs = {PAPER: "paper settings (one-bit before whitening)", REC: "MSNoise defaults"}
vals = []
for p in (PAPER, REC):
    d = xr.open_dataset(MWCS.format(p=p, k=2))
    m = ser(d["median"])
    sm = m.rolling("90D", center=True, min_periods=30).median()
    axs[0].plot(m.index, m, color=cols[p], lw=0.4, alpha=0.25)
    axs[0].plot(sm.index, sm, color=cols[p], lw=1.8, label=labs[p])
    vals += list(sm.dropna().values)
    n = ser(d["n_pairs"])
    axs[2].plot(n.index, n.rolling("30D").mean(), color=cols[p], lw=1.3)
lo, hi = min(vals), max(vals)
axs[0].set_ylim(lo - 0.35 * (hi - lo), hi + 0.35 * (hi - lo))
axs[0].set_title("MWCS 1–2 Hz: median of pairs, thick = 90-day running median", loc="left")
axs[0].legend(frameon=False, fontsize=8, loc="upper right")
d = xr.open_dataset(WCT)
o = d.dvv_oct.median("pair")
vals = []
cmap = plt.get_cmap("viridis")
for k in range(2, o.sizes["fband"]):
    sm = ser(o.isel(fband=k)).rolling("90D", center=True, min_periods=30).median()
    axs[1].plot(sm.index, sm, color=cmap((k - 2) / 2.2), lw=1.8,
                label=f"{d.fband_min.values[k]:.2f}–{d.fband_max.values[k]:.2f} Hz")
    vals += list(sm.dropna().values)
lo, hi = min(vals), max(vals)
axs[1].set_ylim(lo - 0.12 * (hi - lo), hi + 0.12 * (hi - lo))
axs[1].set_title("Wavelet (MSNoise defaults), one transform 0.1–3.9 Hz: dv/v per octave",
                 loc="left")
axs[1].legend(frameon=False, fontsize=8, ncol=3, loc="upper right")
for a in axs[:2]:
    a.axhline(0, color="0.5", lw=0.5)
    a.set_ylabel("dv/v (%)")
    a.grid(axis="y", alpha=0.3)
    a.axvspan(pd.Timestamp("2018-07-01"), pd.Timestamp("2019-03-01"), color="0.92", zorder=-2)
axs[2].set_ylabel("pairs used\n(1–2 Hz, 30-d)")
axs[2].set_ylim(0, 10.5)
axs[2].grid(axis="y", alpha=0.3)
axs[2].xaxis.set_major_formatter(mdates.DateFormatter("%Y"))
fig.savefig(f"{OUT}/axial_compare.png", dpi=100)
plt.close(fig)

# --- clock check (needs clock.pkl from the README snippet; skipped otherwise)
pkl = os.path.join(PAPER, "clock.pkl")
if os.path.exists(pkl):
    D = pickle.load(open(pkl, "rb"))
    fig, axs = plt.subplots(len(STA), 1, figsize=(9, 6.5), sharex=True,
                            constrained_layout=True)
    for ax, s in zip(axs, STA):
        for k, col, lab in ((2, "#d1495b", "1–2 Hz"), (1, "#1b6ca8", "0.1–1 Hz")):
            dl = D[("stack", k)]["delta"]
            c = f"OO.{s}.--"
            if c in dl.columns:
                x = pd.Series(dl[c].values * 1e3, index=pd.to_datetime(dl.index))
                ax.plot(x.index, x.values, lw=0.5, color=col, alpha=0.25)
                xm = x.rolling("60D", center=True, min_periods=20).median()
                ax.plot(xm.index, xm.values, lw=1.6, color=col,
                        label=f"14-day stacks, {lab} (60-day median)")
        ax.axhline(0, color="k", lw=0.4)
        ax.axhspan(-62.5, 62.5, color="0.95", zorder=-2)
        ax.set_ylim(-70, 70)
        ax.set_ylabel(f"{s}\nms")
    axs[0].legend(ncol=2, frameon=False, fontsize=7, loc="upper left")
    axs[0].set_title("Clock error per station (get_clock); grey: ±½ sample at 8 Hz",
                     loc="left")
    axs[-1].xaxis.set_major_formatter(mdates.DateFormatter("%Y"))
    fig.savefig(f"{OUT}/axial_clock.png", dpi=100)
    plt.close(fig)
