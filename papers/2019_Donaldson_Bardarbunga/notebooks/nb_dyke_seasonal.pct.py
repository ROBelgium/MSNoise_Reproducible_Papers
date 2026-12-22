# ---
# jupyter:
#   nbsphinx:
#     execute: never
# ---

# %% [markdown]
"""
# Bárðarbunga 2014: dv/v step across the dyke, seasonal cycle, and the reference

Reproduces Donaldson, Winder, Caudron & White (2019), Sci. Adv. 5, eaax6642,
doi:10.1126/sciadv.aax6642, with MSNoise 2: 12 Cambridge Z7 stations,
single-station EN/EZ/NZ, 2013-08 to 2015-12.

**Run first:** `project_paper.yaml` and `project_recommended.yaml`, e.g.
`python scripts/run_projects.py WORKDIR --only 2019_Donaldson_Bardarbunga`,
then set `MRP_PAPER_DIR` and `MRP_REC_DIR` to the two run folders.
All figures of the README come from `figures/make_figures.py`; this notebook
walks through the same steps.
"""

# %%
import os
import sys

import pandas as pd

HERE = os.path.dirname(os.path.abspath("__file__"))
sys.path.insert(0, os.path.join(HERE, "..", "figures"))
import make_figures as mf

PAPER = os.environ.get("MRP_PAPER_DIR", "run_paper")
REC = os.environ.get("MRP_REC_DIR", "run_recommended")
mf.NAMES["_layout"] = mf.NAMES["split"]
OUT = "nb_out"
os.makedirs(OUT, exist_ok=True)

# %% [markdown]
"""
## 1. Paper settings: stretching per band

0.1–1 Hz: 30-day stacks against a fixed reference before 2014-08-15.
1–4 Hz: 5-day stacks against a rolling reference (previous window), as in
the paper; MSNoise rebuilds the cumulative dv/v from the window-to-window
changes. The paper removed linear trends before and after the dyke instead.
"""

# %%
with mf.project(PAPER) as db:
    paper = mf.fig_paper(db, "stretching", OUT)
    mf.fig_paper(db, "mwcs", OUT)
    steps_paper = mf.station_steps_paper(db)

# %% [markdown]
"""
## 2. Step across the dyke, 0.4–1 Hz

Step = mean dv/v Mar–Jul 2015 minus Mar–Jul 2014 (same season, so the
seasonal cycle cancels). Paper values are read by eye from its Fig. 3C.
"""

# %%
o30 = mf.octaves(REC, "split", "fixed", ("30D", "1D"))
o5 = mf.octaves(REC, "split", "fixed", ("5D", "1D"))
tab = pd.DataFrame({"paper_fig3C": pd.Series(mf.PAPER_STEP), "paper_settings": steps_paper,
                    "defaults": mf.station_steps_oct(o30)}).sort_values("paper_settings")
mf.fig_step(tab, OUT)
tab.round(2)

# %% [markdown]
"""
## 3. MSNoise 2 defaults: wavelet dv/v per octave

One band 0.1–4 Hz, fixed reference before the dyke, dv/v read per octave.
Octaves 0.21–0.44, 0.44–0.91, 0.91–1.91 and 1.91–4 Hz stand in for the
paper's four bands.
"""

# %%
mf.fig_defaults(paper, o30, o5, OUT).round(2)

# %% [markdown]
"""
## 4. Reference vs method at 1–4 Hz

Two test branches (in the YAMLs): stretching with a fixed reference, and the
defaults wavelet with a rolling reference. With the same reference, both
methods give the same curve; the reference decides the long-term rise and
most of the seasonal amplitude.
"""

# %%
with mf.project(PAPER) as db:
    rt = mf.fig_reftest(db, REC, "split", OUT)
rt.round(2)
