# Vatnajökull 2014–2015: locating noise sources from daily CCFs

**Kind:** case study of `MSNoiseResult.locate` (2-D source location from moving-stack CCFs).
**Network:** Z7, Cambridge Volcano Seismology (doi:10.7914/SN/Z7_2010), EarthScope.
**Period:** May 2014 – October 2015: the Bárðarbunga dyke (16–31 Aug 2014), the
Holuhraun eruption (31 Aug 2014 – 27 Feb 2015) and the summers before and after.

## Method

- Daily ZZ CCFs: 20 Hz, 1800 s windows, MSNoise default normalisation and whitening.
- Bands as in Nowé et al. (2021): 0.5–1, 1–4 and 4–8 Hz.
- Location, daily, on a 2 km grid (240 × 210 km around the network centre),
  constant velocity 1.89 km/s (0.5–1 Hz) and 2.79 km/s (above), Nowé et al.'s values:
  - `abs`: |CCF| averaged over ±1 s around the predicted lag, mean over pairs
    (Ballmer et al. 2013; Nowé et al. 2021);
  - `prod`: envelopes (smoothed over 1/fmin), product of pair likelihoods with a
    floor of 0.05 (after Li & Gudmundsson 2020), with 68 % / 95 % regions.
- 22 stations requested; 13–18 have data on a given day (136 pairs during the eruption).

**Not a reproduction of Nowé et al. (2021).** That paper is about the southern
Vatnajökull sources (a permanent oceanic source and a seasonal glacial-river
source) and relies on IMO (VI) stations (IEY, JOK, KSK, …) that are not on
FDSN. Here the Z7 stations cluster north of Vatnajökull, around the dyke.

## Results

![Daily peaks](figures/vatna_track.png)
![Mean maps](figures/vatna_maps.png)
![Peak density during the eruption](figures/vatna_density.png)

Daily maps, 1–4 Hz, sum (Ballmer et al. 2013) against product of pair likelihoods (Li & Gudmundsson 2020):

![Key days](figures/vatna_series.png)
![Daily maps, animated](figures/vatna_daily.gif)

*MSNoise 2.0.0a2.dev (master after #853), run 2026-12-21; `figures/make_figures.py`,
`figures/make_animation.py` (the GIF has 12 colours to stay small).*

- The product maps are much sharper than the sum maps for the same day: one pair far
  from the source cannot spread the map, it only multiplies it by a factor ≥ the floor.

- **Eruption (Sep 2014 – Feb 2015): the eruption site, in every band.**

  | band | `abs` median peak | `prod` median peak | 68 % of days within | `prod` 68 % region (median semi-axis) |
  |---|---|---|---|---|
  | 0.5–1 Hz | 64.886 N, 16.837 W | 64.885 N, 16.821 W | 3.2 km | 3.8 km |
  | 1–4 Hz | 64.869 N, 16.807 W | 64.869 N, 16.803 W | 3.1 km | 4.5 km |
  | 4–8 Hz | 64.852 N, 16.830 W | 64.836 N, 16.822 W | 5.0 km | 2.6 km |

  - The signal disappears in March 2015, right after the end of the eruption (27 Feb).
  - Nowé et al. (2021) saw it in 0.5–8 Hz from mid-August 2014 to the end of February 2015,
    with grid-search maxima a few km north of the dyke path.
- **Dyke propagation (Aug 2014), 1–4 Hz:** 17–23 Aug at 64.51–64.66 N, 16.86–17.24 W
  (under Dyngjujökull), then north to 64.8–64.9 N from 26–29 Aug, at the
  eruption site. This is the path tracked by seismicity and by seismic amplitude
  ratios (Caudron et al. 2018, doi:10.1002/2017JB014660). It is a qualitative match;
  the daily SARA positions were not compared one by one.
- **Outside the eruption:**
  - 0.5–1 Hz peaks sit on the eastern grid edge: distant (oceanic) sources, located in
    direction only, as in Nowé et al.
  - 4–8 Hz, March–October 2015: a stable peak at 64.90 N, 16.37 W, not identified
    (near the Jökulsá á Fjöllum river, but it could be a local station effect).
  - The seasonal source of Nowé et al. (near Hverfisfljót, south of Síðujökull) is not
    found: few pairs here see it. A run on the southern stations only (KALF, LAUF, SKAF,
    SVIN, BHAF, SYLG) is the next test.
- **Related work on these data:** Donaldson et al. (2019, doi:10.1126/sciadv.aax6642)
  dv/v and the dyke strain; Donaldson's thesis also locates the Holuhraun tremor from
  CCF peaks; Brenot et al. (2026, doi:10.26443/seismica.v5i2.2006) at Askja.

## Run

```sh
python scripts/run_projects.py WORKDIR --only 2014_Vatnajokull_SourceLocation
MRP_RUN_DIR=WORKDIR/2014_Vatnajokull_SourceLocation python notebooks/nb_sources.pct.py
MRP_LOC_DIR=WORKDIR/2014_Vatnajokull_SourceLocation/locate python figures/make_figures.py
MRP_LOC_DIR=WORKDIR/2014_Vatnajokull_SourceLocation/locate python figures/make_animation.py
```

- `preprocess_store: N`: data streamed from EarthScope, about 10 MB per station-day.
- Disk: the daily CCFs and daily stacks of 3 bands take about 22 MB per day (12 GB
  for the period). Our run worked in month chunks and deleted them after each
  month's location (a few minutes of compute per month).
