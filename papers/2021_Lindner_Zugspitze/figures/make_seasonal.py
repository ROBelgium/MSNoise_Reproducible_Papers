import numpy as np, pandas as pd, xarray as xr, matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
import importlib.util, sys

plt.rcParams.update({"font.family": "DejaVu Sans", "font.size": 9, "axes.spines.top": False, "axes.spines.right": False})
spec = importlib.util.spec_from_file_location("jc", "jam_compare.py")
# reuse helpers without running the module's plotting: copy minimal helpers
B = "/tmp/claude-0/s/635795007303/scratchpad/perma/jam/OUTPUT/preprocess_1/cc_1/"
M = {"stretching": "stretching_1/stretching_dvv_1", "mwcs": "mwcs_1/mwcs_dtt_1/mwcs_dtt_dvv_1"}


def load(f, r, m):
    try:
        return xr.open_dataset(f"{B}{f}/stack_1/{r}/{M[m]}/_output/10D_1D/dvv_pairs_CC_ZZ.nc")
    except FileNotFoundError:
        return None


def ser(ds, p, v="dvv"):
    s = ds[v].sel(pair=p).to_series(); s.index = pd.to_datetime(s.index); return s


def james_daily(m, M_=10):
    m = m.asfreq("1D"); return (m.fillna(0).cumsum() / M_).where(m.notna())


def drift(x, fx, a0, a1):
    t = [pd.Timestamp(a[0]) + (pd.Timestamp(a[1]) - pd.Timestamp(a[0])) / 2 for a in (a0, a1)]
    d = [fx[a[0]:a[1]].mean() - x[a[0]:a[1]].mean() for a in (a0, a1)]
    tt = np.asarray((x.index - t[0]).total_seconds()) / (t[1] - t[0]).total_seconds()
    return x + d[0] + (d[1] - d[0]) * tt


# ---- Figure 1: James (7J) ----
panels = [("7J.R2B.--:7J.R2C.--", "filter_2", "stretching", "refstack_1", ("2014-12-15", "2015-01-31"), ("2015-02-15", "2015-03-02"), "R2B–R2C, 5–10 Hz, stretching"),
          ("7J.R2B.--:7J.R2C.--", "filter_2", "mwcs", "refstack_1", ("2014-12-15", "2015-01-31"), ("2015-02-01", "2015-02-14"), "R2B–R2C, 5–10 Hz, MWCS"),
          ("7J.R1B.--:7J.R2B.--", "filter_1", "stretching", "refstack_3", ("2014-05-20", "2014-06-05"), ("2014-11-01", "2014-11-30"), "R1B–R2B, 13–17 Hz (paper band), stretching")]
fig, ax = plt.subplots(1, 3, figsize=(13, 3.6))
for a, (p, f, m, fr, a0, a1, title) in zip(ax, panels):
    fx = ser(load(f, fr, m), p)
    ds4 = load(f, "refstack_4", m)
    rel, rec = ser(ds4, p, "dvv_relative"), ser(ds4, p, "dvv")
    rec = rec + (fx[a0[0]:a0[1]].mean() - rec[a0[0]:a0[1]].mean())
    acc = james_daily(rel)
    acc0 = acc + (fx[a0[0]:a0[1]].mean() - acc[a0[0]:a0[1]].mean())
    accd = drift(acc, fx, a0, a1)
    a.plot(fx.index, fx, color="#1d2733", lw=1.8, label="fixed reference")
    a.plot(acc0.index, acc0, color="#c05621", lw=0.9, alpha=0.6, label="James: Σ adjacent / M")
    a.plot(accd.index, accd, color="#c05621", lw=1.3, ls="--", label="James: + linear drift correction")
    a.plot(rec.index, rec, color="#2b6cb0", lw=1.5, label="MSNoise: least-squares reconstruction")
    a.axhline(0, color="0.75", lw=0.5); a.set_title(title, fontsize=9); a.tick_params(axis="x", rotation=30)
    a.set_ylim(-14, 14 if m == "stretching" else 14)
ax[0].set_ylabel("dv/v (%)"); ax[0].legend(fontsize=7, loc="upper left", frameon=False)
fig.tight_layout(); fig.savefig("fig_james.png", dpi=200)

# ---- Figure 2: Zugspitze ----
Z = "/tmp/claude-0/s/635795007303/scratchpad/perma/zugs/OUTPUT/preprocess_1/cc_1/filter_1/stack_1/"
def zget(r, st, comp):
    ds = xr.open_dataset(f"{Z}{r}/stretching_{st}/stretching_dvv_{st}/_output/30D_2D/dvv_pairs_SC_{comp}.nc")
    s = ds["dvv"].isel(pair=0).to_series(); s.index = pd.to_datetime(s.index); return s
fig, ax = plt.subplots(2, 1, figsize=(13, 5.6), sharex=True)
cols = {"EN": "#1d2733", "EZ": "#2b6cb0", "NZ": "#9c4221"}
for k, (st, lab) in enumerate([("2", "early coda 0.3–3 s"), ("3", "late coda 3–10 s")]):
    a = ax[k]
    for comp in ["EN", "EZ", "NZ"]:
        s1 = zget("refstack_1", st, comp)["2006-02-10":"2017-08-10"]
        s3 = zget("refstack_3", st, comp)["2019-04-10":]
        a.plot(s1.index, s1, color=cols[comp], lw=0.8, label=comp)
        a.plot(s3.index, s3, color=cols[comp], lw=0.8)
    for t, txt in [("2017-08-10", "CMG-3T"), ("2019-04-10", "Trillium-C, new site")]:
        a.axvline(pd.Timestamp(t), color="0.5", lw=0.7, ls="--")
        a.text(pd.Timestamp(t), 2.6, " " + txt, fontsize=7, color="0.4")
    a.axhline(0, color="0.75", lw=0.5); a.set_ylim(-3, 3); a.set_ylabel(f"dv/v (%)\n{lab}")
ax[0].legend(ncol=3, fontsize=8, frameon=False, loc="lower left")
ax[0].set_title("BW.ZUGS single-station cross-components, 2–8 Hz, 30-day stacks, stretching; fixed reference per sensor epoch (2008–2016 and 2020–2025)", fontsize=9)
fig.tight_layout(); fig.savefig("fig_zugs.png", dpi=200)
print("ok")
