"""Figures for the Donaldson et al. (2019) reproduction.

Usage (from anywhere)::

    python make_figures.py --paper RUN_PAPER --recommended RUN_RECOMMENDED
    python make_figures.py --combined RUN      # one project holding both branches

RUN_* are MSNoise project folders (with db.ini) initialised from
``project_paper.yaml`` and ``project_recommended.yaml``. ``--combined`` is
the layout of the validation run (both branches on one preprocessing; step
names differ, see ``NAMES``). Figures and tables are written next to this
script unless ``--out`` is given.
"""
import argparse
import os
from contextlib import contextmanager

import matplotlib
import matplotlib.ticker
import numpy as np
import pandas as pd
import xarray as xr

matplotlib.use("Agg")
import matplotlib.pyplot as plt

COMPS = ("EN", "EZ", "NZ")
DYKE = (pd.Timestamp("2014-08-16"), pd.Timestamp("2015-02-27"))
PRE = ("2013-09-01", "2014-08-15")
STEP_BEFORE, STEP_AFTER = ("2014-03-01", "2014-07-31"), ("2015-03-15", "2015-07-31")
BAND = {1: "0.1-0.4 Hz", 2: "0.4-1 Hz", 3: "1-2 Hz", 4: "2-4 Hz"}
STACK = {1: ("30D", "1D"), 2: ("30D", "1D"), 3: ("5D", "1D"), 4: ("5D", "1D")}
OCT = {1: 1, 2: 2, 3: 3, 4: 4}  # octave index: 0.21-0.44, 0.44-0.91, 0.91-1.9, 1.9-4 Hz
# Read by eye from Donaldson et al. (2019) Fig. 3C (+-0.05 %, KOLL/FLAT +-0.1 %).
PAPER_STEP = {"FLUR": 0.78, "KVER": 0.50, "HRIM": 0.30, "LIND": 0.12,
              "KOLL": -0.15, "FLAT": -0.20, "VONK": -0.27, "TOHR": -0.52}
BARDARBUNGA, HOLUHRAUN = (-17.53, 64.64), (-16.83, 64.87)

# Step names per layout. paper: stretching/mwcs branch; rec: wavelet branch.
NAMES = {
    "split": {
        "cc_p": "cc_1", "stack_p": {1: "stack_1", 2: "stack_1", 3: "stack_2", 4: "stack_2"},
        "ref_p": {1: "refstack_1", 2: "refstack_1", 3: "refstack_2", 4: "refstack_2"},
        "ref_p_fixed": "refstack_3", "st_fixed": {3: 5, 4: 6},
        "rec": "preprocess_1/cc_1/filter_1/stack_1/{ref}/wavelet_{n}/wavelet_dtt_{n}/wavelet_dtt_dvv_{n}",
        "rec_fixed": ("refstack_1", 1), "rec_rolling": ("refstack_2", 2)},
    "combined": {
        "cc_p": "cc_1", "stack_p": {1: "stack_1", 2: "stack_1", 3: "stack_2", 4: "stack_2"},
        "ref_p": {1: "refstack_1", 2: "refstack_1", 3: "refstack_2", 4: "refstack_2"},
        "ref_p_fixed": "refstack_5", "st_fixed": {3: 5, 4: 6},
        "rec": "preprocess_1/cc_2/filter_5/stack_3/{ref}/wavelet_{n}/wavelet_dtt_{n}/wavelet_dtt_dvv_{n}",
        "rec_fixed": ("refstack_3", 1), "rec_rolling": ("refstack_4", 2)},
}

plt.rcParams.update({"font.size": 8, "axes.titlesize": 8.5, "axes.spines.top": False,
                     "axes.spines.right": False, "legend.frameon": False})
DPI = 110
INK, GREY, BLUE, ORANGE, RED = "#1d2733", "#9aa3ad", "#2f6fae", "#d9822b", "#b8453a"


@contextmanager
def project(path):
    """chdir into a project so msnoise.core.db.connect() picks its db.ini."""
    old = os.getcwd()
    os.chdir(path)
    try:
        from msnoise.core.db import connect
        yield connect()
    finally:
        os.chdir(old)


def shade(ax):
    ax.axvspan(*DYKE, color="0.92", zorder=0, lw=0)


def net_mean(db, names, ms):
    """Network mean over components of MSNoise dv/v (stretching or MWCS)."""
    from msnoise.results import MSNoiseResult
    res = MSNoiseResult.from_names(db, names).get_dvv(pair_type="SC", mov_stack=ms)
    comps = {k[1] if isinstance(k, tuple) else str(k): v["mean"].to_series() for k, v in res.items()}
    return pd.DataFrame(comps)


def pairs(db, names, ms):
    from msnoise.results import MSNoiseResult
    return MSNoiseResult.from_names(db, names).get_dvv_pairs(pair_type="SC", mov_stack=ms)


def season_step(s):
    return s[STEP_AFTER[0]:STEP_AFTER[1]].mean() - s[STEP_BEFORE[0]:STEP_BEFORE[1]].mean()


def p2p(s):
    pre = s[PRE[0]:PRE[1]].dropna()
    return np.nanpercentile(pre, 95) - np.nanpercentile(pre, 5)


def octaves(root, layout, which, ms):
    ref, n = NAMES[layout]["rec_" + which]
    p = os.path.join(root, "OUTPUT", NAMES[layout]["rec"].format(ref=ref, n=n))
    p = os.path.join(p, "_output", f"{ms[0]}_{ms[1]}")
    if not os.path.isdir(p):
        return None
    ds = [xr.open_dataset(os.path.join(p, f"dvv_pairs_SC_{c}.nc")) for c in COMPS]
    o = xr.concat([d["dvv_oct"] for d in ds], "comp")
    return o.assign_coords(fmin=("fband", ds[0].fband_min.values), fmax=("fband", ds[0].fband_max.values))


def fig_stations(db, steps, out):
    from msnoise.core.stations import get_stations
    st = {s.sta: (s.X, s.Y) for s in get_stations(db, all=True)}
    fig, axs = plt.subplots(1, 2, figsize=(9, 4.2), sharey=True)
    vmax = 1.0
    for ax, (title, step) in zip(axs, steps.items()):
        for name, (x, y) in st.items():
            v = step.get(name, np.nan)
            ax.scatter(x, y, s=70, c=[[0.85, 0.85, 0.85]] if np.isnan(v) else [v], cmap="RdBu",
                       vmin=-vmax, vmax=vmax, edgecolor=INK, lw=0.6, zorder=3)
            ax.annotate(name, (x, y), xytext=(5, 3), textcoords="offset points", fontsize=7)
        ax.plot(*zip(BARDARBUNGA, HOLUHRAUN), color=RED, lw=2, alpha=0.6, zorder=2)
        ax.scatter(*BARDARBUNGA, marker="^", s=90, color=RED, zorder=4)
        ax.scatter(*HOLUHRAUN, marker="*", s=110, color=RED, zorder=4)
        ax.annotate("Bárðarbunga", BARDARBUNGA, xytext=(5, -10), textcoords="offset points", fontsize=7, color=RED)
        ax.annotate("Holuhraun", HOLUHRAUN, xytext=(6, -2), textcoords="offset points", fontsize=7, color=RED)
        ax.set_aspect(1 / np.cos(np.radians(65)))
        ax.set_title(title)
        ax.set_xlabel("longitude (°)")
        ax.xaxis.set_major_locator(matplotlib.ticker.MaxNLocator(4))
    axs[0].set_ylabel("latitude (°)")
    sm = plt.cm.ScalarMappable(cmap="RdBu", norm=plt.Normalize(-vmax, vmax))
    fig.colorbar(sm, ax=axs, shrink=0.8, label="0.4-1 Hz dv/v step (%)")
    fig.text(0.01, 0.01, "Red line: dyke path, schematic (Bárðarbunga caldera to the Holuhraun fissure).", fontsize=6.5, color=GREY)
    fig.savefig(os.path.join(out, "stations.png"), dpi=DPI, bbox_inches="tight")
    plt.close(fig)


def fig_ccf(root, out, sta="FLUR", comp="NZ", ndays=183):
    fig, axs = plt.subplots(1, 4, figsize=(10, 3.6), sharey=True)
    days = pd.date_range("2013-08-01", periods=ndays)
    for ax, k in zip(axs, (1, 2, 3, 4)):
        d = os.path.join(root, "OUTPUT", f"preprocess_1/cc_1/filter_{k}/_output/daily/{comp}/Z7.{sta}.--_Z7.{sta}.--")
        rows, t = [], None
        for day in days:
            f = os.path.join(d, f"{day:%Y-%m-%d}.nc")
            if os.path.exists(f):
                x = xr.open_dataset(f)
                t = x.taxis.values
                c = x.CCF.values.astype(float)
                rows.append(c / (np.abs(c).max() or 1))
            else:
                rows.append(None)
        n = len(t)
        img = np.array([r if r is not None else np.full(n, np.nan) for r in rows])
        ax.imshow(img, aspect="auto", cmap="RdBu_r", vmin=-0.5, vmax=0.5, interpolation="none",
                  extent=[t[0], t[-1], ndays, 0])
        ax.set_xlim(-60, 60)
        ax.set_title(BAND[k])
        ax.set_xlabel("lag (s)")
    axs[0].set_yticks([0, 31, 61, 92, 123, 153])
    axs[0].set_yticklabels(["Aug 2013", "Sep", "Oct", "Nov", "Dec", "Jan 2014"])
    fig.suptitle(f"{sta} {comp}, daily single-station correlations (paper settings), normalised per day", fontsize=9)
    fig.tight_layout()
    fig.savefig(os.path.join(out, "ccf.png"), dpi=DPI)
    plt.close(fig)


def fig_paper(db, method, out):
    fig, axs = plt.subplots(4, 1, figsize=(9, 9), sharex=True)
    res = {}
    for ax, k in zip(axs, (1, 2, 3, 4)):
        N = NAMES["_layout"]
        names = ["preprocess_1", N["cc_p"], f"filter_{k}", N["stack_p"][k], N["ref_p"][k]]
        names += ([f"stretching_{k}", f"stretching_dvv_{k}"] if method == "stretching"
                  else [f"mwcs_{k}", f"mwcs_dtt_{k}", f"mwcs_dtt_dvv_{k}"])
        df = net_mean(db, names, STACK[k])
        for c, col in zip(COMPS, (BLUE, ORANGE, INK)):
            if c in df:
                ax.plot(df.index, df[c], lw=0.8, color=col, label=c)
        m = df.mean(axis=1)
        res[k] = m
        shade(ax)
        refl = "fixed ref" if k <= 2 else "rolling ref"
        ax.set_title(f"{BAND[k]}, {STACK[k][0]} stacks, {refl}; pre-dyke 5-95 % range {p2p(m):.2f} %", loc="left")
        ax.set_ylabel("dv/v (%)")
        ax.legend(ncol=3, loc="upper left")
    fig.suptitle(f"Paper settings, {method}, network mean per component (12 stations)", fontsize=9)
    fig.tight_layout()
    fig.savefig(os.path.join(out, f"paper_{method}.png"), dpi=DPI)
    plt.close(fig)
    return res


def station_steps_paper(db):
    N = NAMES["_layout"]
    names = ["preprocess_1", N["cc_p"], "filter_2", N["stack_p"][2], N["ref_p"][2], "stretching_2", "stretching_dvv_2"]
    out = {}
    for d in pairs(db, names, STACK[2]).values():
        for p in d.pair.values:
            out.setdefault(str(p).split(".")[1], []).append(season_step(d["dvv"].sel(pair=p).to_series()))
    return pd.Series({k: np.nanmean(v) for k, v in out.items()})


def station_steps_oct(o):
    s = o.isel(fband=OCT[2]).mean("comp")
    v = s.sel(times=slice(*STEP_AFTER)).mean("times") - s.sel(times=slice(*STEP_BEFORE)).mean("times")
    v = v.to_series()
    v.index = [str(i).split(".")[1] for i in v.index]
    return v


def fig_step(tab, out):
    fig, axs = plt.subplots(1, 2, figsize=(8, 3.9))
    for ax, col, lab in zip(axs, ("paper_settings", "defaults"), ("paper settings (stretching)", "MSNoise 2 defaults (wavelet, 0.44-0.91 Hz octave)")):
        c = tab[["paper_fig3C", col]].dropna()
        r = np.corrcoef(c.iloc[:, 0], c.iloc[:, 1])[0, 1]
        ax.plot([-1, 1.3], [-1, 1.3], color=GREY, lw=0.8)
        ax.scatter(c.iloc[:, 0], c.iloc[:, 1], color=RED, zorder=3, s=22)
        for s, (a, b) in c.iterrows():
            ax.annotate(s, (a, b), xytext=(4, 2), textcoords="offset points", fontsize=7)
        ax.set_xlim(-1, 1.3)
        ax.set_ylim(-1, 1.3)
        ax.set_aspect("equal")
        ax.set_xlabel("paper, Fig. 3C, read by eye (%)")
        ax.set_ylabel(f"{lab.split(' (')[0]} (%)")
        ax.set_title(f"{lab}\nr = {r:.2f}, {len(c)} stations")
    fig.suptitle("0.4-1 Hz dv/v step across the dyke: Mar-Jul 2015 minus Mar-Jul 2014", fontsize=9)
    fig.tight_layout()
    fig.savefig(os.path.join(out, "step.png"), dpi=DPI)
    plt.close(fig)


def fig_defaults(paper, o30, o5, out):
    fig, axs = plt.subplots(4, 1, figsize=(9, 9), sharex=True)
    rows = []
    for ax, k in zip(axs, (1, 2, 3, 4)):
        o = (o30 if k <= 2 else o5).isel(fband=OCT[k])
        lo, hi = float(o.fmin), float(o.fmax)
        w = o.mean(("comp", "pair")).to_series()
        p = paper[k]
        ax.plot(p.index, p.values, lw=0.9, color=INK, label=f"paper settings, stretching {BAND[k]}")
        ax.plot(w.index, w.values, lw=0.9, color=BLUE, label=f"MSNoise 2 defaults, wavelet {lo:.2f}-{hi:.2f} Hz, fixed ref")
        shade(ax)
        ax.set_ylabel("dv/v (%)")
        ax.legend(loc="upper left")
        j = pd.concat([p, w], axis=1).dropna()
        pre = j[:PRE[1]]
        rows.append({"band": BAND[k], "octave": f"{lo:.2f}-{hi:.2f}", "r_all": np.corrcoef(j.iloc[:, 0], j.iloc[:, 1])[0, 1],
                         "r_predyke": np.corrcoef(pre.iloc[:, 0], pre.iloc[:, 1])[0, 1], "p2p_paper": p2p(p), "p2p_defaults": p2p(w)})
    fig.suptitle("Paper settings vs MSNoise 2 defaults, network mean (30-day stacks below 1 Hz, 5-day above)", fontsize=9)
    fig.tight_layout()
    fig.savefig(os.path.join(out, "defaults_vs_paper.png"), dpi=DPI)
    plt.close(fig)
    return pd.DataFrame(rows)


def fig_reftest(paper_db, rec_root, layout, out):
    N = NAMES[layout]
    o_fix, o_roll = octaves(rec_root, layout, "fixed", ("5D", "1D")), octaves(rec_root, layout, "rolling", ("5D", "1D"))
    fig, axs = plt.subplots(2, 1, figsize=(9, 6), sharex=True)
    rows = []
    for ax, k in zip(axs, (3, 4)):
        base = ["preprocess_1", N["cc_p"], f"filter_{k}", N["stack_p"][k]]
        kb = N["st_fixed"][k]
        S = {}
        S["stretching, rolling ref (paper)"] = net_mean(paper_db, base + [N["ref_p"][k], f"stretching_{k}", f"stretching_dvv_{k}"], STACK[k]).mean(axis=1)
        try:
            S["stretching, fixed ref"] = net_mean(paper_db, base + [N["ref_p_fixed"], f"stretching_{kb}", f"stretching_dvv_{kb}"], STACK[k]).mean(axis=1)
        except Exception as e:  # noqa: BLE001  (test branch not run)
            print("skip fixed-ref stretching:", e)
        if o_roll is not None:
            S["wavelet, rolling ref"] = o_roll.isel(fband=OCT[k]).mean(("comp", "pair")).to_series()
        if o_fix is not None:
            S["wavelet, fixed ref (defaults)"] = o_fix.isel(fband=OCT[k]).mean(("comp", "pair")).to_series()
        style = {"stretching, rolling ref (paper)": (INK, "-"), "stretching, fixed ref": (GREY, "-"),
                 "wavelet, rolling ref": (ORANGE, "-"), "wavelet, fixed ref (defaults)": (BLUE, "-")}
        for n, s in S.items():
            ax.plot(s.index, s.values, lw=0.9, color=style[n][0], label=n)
            rows.append({"band": BAND[k], "variant": n, "p2p_predyke": p2p(s), "step_2015_2014": season_step(s)})
        shade(ax)
        ax.set_ylim(-2.5, 2.5)
        ax.set_ylabel("dv/v (%)")
        ax.set_title(f"{BAND[k]}, 5-day stacks", loc="left")
        ax.legend(loc="lower right", ncol=2)
    fig.suptitle("Reference (rolling vs fixed) x method (stretching vs wavelet); y-axis clipped at ±2.5 %", fontsize=9)
    fig.tight_layout()
    fig.savefig(os.path.join(out, "ref_test.png"), dpi=DPI)
    plt.close(fig)
    return pd.DataFrame(rows)


def main():
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("--paper")
    ap.add_argument("--recommended")
    ap.add_argument("--combined")
    ap.add_argument("--out", default=os.path.dirname(os.path.abspath(__file__)))
    ap.add_argument("--all", action="store_true", help="also daily CCF and MWCS figures (report only)")
    a = ap.parse_args()
    if a.combined:
        layout, P, R = "combined", os.path.abspath(a.combined), os.path.abspath(a.combined)
    elif a.paper and a.recommended:
        layout, P, R = "split", os.path.abspath(a.paper), os.path.abspath(a.recommended)
    else:
        ap.error("give --combined, or both --paper and --recommended")
    NAMES["_layout"] = NAMES[layout]
    out = os.path.abspath(a.out)
    os.makedirs(out, exist_ok=True)

    o30, o5 = octaves(R, layout, "fixed", ("30D", "1D")), octaves(R, layout, "fixed", ("5D", "1D"))
    with project(P) as db:
        paper = fig_paper(db, "stretching", out)
        if a.all:
            fig_ccf(P, out)
            fig_paper(db, "mwcs", out)
        tab = pd.DataFrame({"paper_fig3C": pd.Series(PAPER_STEP), "paper_settings": station_steps_paper(db),
                            "defaults": station_steps_oct(o30)})
        tab = tab.sort_values("paper_settings")
        fig_step(tab, out)
        fig_stations(db, {"Paper settings (stretching)": tab.paper_settings.to_dict(),
                          "MSNoise 2 defaults (wavelet)": tab.defaults.to_dict()}, out)
        rt = fig_reftest(db, R, layout, out)
    dv = fig_defaults(paper, o30, o5, out)
    tab.round(2).to_csv(os.path.join(out, "step_0.4-1Hz.csv"), index_label="station")
    dv.round(2).to_csv(os.path.join(out, "defaults_vs_paper.csv"), index=False)
    rt.round(2).to_csv(os.path.join(out, "ref_test.csv"), index=False)
    print(tab.round(2).to_string(), "\n")
    print(dv.round(2).to_string(index=False), "\n")
    print(rt.round(2).to_string(index=False))


if __name__ == "__main__":
    main()
