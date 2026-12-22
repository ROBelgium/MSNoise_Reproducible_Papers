# Donaldson et al. (2019) — Bárðarbunga dyke and seasonal dv/v, Iceland

**Full title:** Crustal seismic velocity responds to a magmatic intrusion and seasonal loading in Iceland's Northern Volcanic Zone
**DOI:** [10.1126/sciadv.aax6642](https://doi.org/10.1126/sciadv.aax6642) — Sci. Adv., 5, eaax6642
**Authors:** C. Donaldson, T. Winder, C. Caudron, R. S. White

## Summary

The paper correlates 10 years of noise (2008–2018) on 51 stations around
Bárðarbunga with MSNoise 1.x. It uses single-station cross-component
correlations (EN, EZ, NZ) in five bands. Its findings:
- The 2014 Bárðarbunga–Holuhraun dyke changed dv/v at 0.4–1 Hz by up to about ±0.8 %.
  - The sign follows the modelled volumetric strain: a decrease where the crust opened and an increase where it was squeezed.
  - The fit to the strain model is R² = 0.80.
- A seasonal cycle appears in all bands, largest at high frequency (up to about 1.5 %).
  - The paper explains it by elastic loading (snow and air pressure) and groundwater pore pressure.
  - Frost is ruled out.
  - At 0.1–0.4 Hz the cycle is from loading only (0.07 %/m, r = 0.64).
  - At 2–4 Hz it fits loading plus pore pressure (R² = 0.48).

## Network & stations

![Stations and 0.4-1 Hz step](figures/stations.png)

- **Z7** (University of Cambridge, Iceland), EarthScope.
  - Stations: ASK, FLAT, FLUR, HRIM, KOLL, KVER, LIND, RIFR, SVAD, TOHR, UTYR, VONK.
  - These are the Cambridge stations with HH? data from 2013-08 to 2015-12.
- Not available over FDSN: IMO (VI), UCD and BGS stations, and DYN and JONS (in the paper's Fig. 3C).
- 481 of about 10,500 station-days are missing at EarthScope. These are real archive gaps: ASK 160, SVAD 92, FLAT 82, TOHR 59 days.

## Processing notes

- Both projects:
  - single-station EN, EZ, NZ, 10 Hz (0.01–4 Hz), 30-min windows, lags ±120 s;
  - fixed reference 2013-08-01 → 2014-08-15, before the dyke;
  - preprocessed days stored once (`preprocess_store: Y`, about 110 MB per day).
- `project_paper.yaml`, from the paper's Table S1:
  - 3×RMS clipping before whitening;
  - bands 0.1–0.4, 0.4–1, 1–2 and 2–4 Hz;
  - 30-day stacks with the fixed reference below 1 Hz;
  - 5-day stacks with a **rolling reference** (previous window, dv/v rebuilt by MSNoise) above 1 Hz;
  - MWCS and stretching windows, lags and ranges per band from Table S1;
  - stretching cc ≥ 0.4, MWCS coherence ≥ 0.6;
  - **test branch** `refstack_3` / `stretching_5,6`: 1–4 Hz stretching against the fixed reference.
- `project_recommended.yaml`, MSNoise 2 defaults:
  - default normalisation;
  - one band 0.1–4 Hz, 30-day and 5-day stacks, fixed reference;
  - wavelet dv/v read per octave (`dvv_freq_agg: octave`);
  - **test branch** `refstack_2` / `wavelet_2`: the same wavelet chain against a rolling reference. It takes about 4× longer.
- Not done:
  - the 4–16 Hz band, which needs 50 Hz sampling;
  - the paper's linear detrending before and after the dyke;
  - the paper's month-by-month step. Here the step is the mean of Mar–Jul 2015 minus Mar–Jul 2014, the same season each year.
- Run: 2 workers, 283 chunks of 3 days. About 9 h for the correlations, then 25 min for the wavelet (fixed reference) and 1.5 h with the rolling reference.

## Status

*All figures: MSNoise 2.0.0a1.dev (master after #853), run 2026-12-22, made with
`figures/make_figures.py --combined RUN` (both projects in one run folder).
They show our results, not the paper's figures. Tables: `figures/*.csv`.*

**Correlations** (`make_figures.py --all` adds the daily CCF and MWCS figures).
0.1–0.4 and 0.4–1 Hz are stable over months. 1–2 Hz varies from day to day.
2–4 Hz is dominated by the zero-lag peak. MWCS gives the same shapes as stretching.

![Paper settings, stretching](figures/paper_stretching.png)

### 1. Dyke step at 0.4–1 Hz: validated

![Step vs paper](figures/step.png)

| Station | Paper, Fig. 3C (by eye) | Paper settings | MSNoise defaults (0.44–0.91 Hz octave) |
|---|---|---|---|
| FLUR | +0.78 | +1.02 | +1.17 |
| KVER | +0.50 | +0.44 | +0.44 |
| HRIM | +0.30 | +0.37 | +0.28 |
| LIND | +0.12 | +0.14 | +0.19 |
| FLAT | −0.20 | +0.10 | +0.05 |
| KOLL | −0.15 | −0.29 | −0.09 |
| VONK | −0.27 | −0.29 | −0.48 |
| TOHR | −0.52 | −0.72 | −0.42 |
| ASK | – | −0.38 | −0.38 |
| SVAD, UTYR, RIFR | – | −0.03 to +0.01 | −0.06 to +0.06 |

- r = 0.96 with the paper's settings and r = 0.94 with the MSNoise defaults, against Fig. 3C on 8 stations.
- The two MSNoise runs agree with each other at r = 0.96.
- Signs agree except at FLAT, where the reading of the paper's figure is least certain (±0.1 %).
- FLUR and TOHR give larger values. Likely causes: one year on each side instead of four, a different step definition, and 12 stations instead of 51.

### 2. MSNoise defaults vs paper settings

![Defaults vs paper](figures/defaults_vs_paper.png)

| Paper band | Default octave | r (all) | r (pre-dyke) | 5–95 % range, paper settings | 5–95 % range, defaults |
|---|---|---|---|---|---|
| 0.1–0.4 Hz | 0.21–0.44 Hz | 0.43 | 0.84 | 0.06 % | 0.12 % |
| 0.4–1 Hz | 0.44–0.91 Hz | 0.46 | 0.99 | 0.25 % | 0.28 % |
| 1–2 Hz | 0.91–1.91 Hz | 0.22 | 0.83 | 0.78 % | 0.34 % |
| 2–4 Hz | 1.91–4.00 Hz | 0.21 | 0.41 | 1.40 % | 0.27 % |

- Below 1 Hz the two agree before the dyke, with r = 0.99 at 0.4–1 Hz.
- They diverge during the eruption, when stretching against the fixed reference fails (tremor, earthquakes). The wavelet stays stable.
- The 0.21–0.44 Hz octave drops by about 0.2 % during the eruption. The paper's settings give no such drop.
- Above 1 Hz, the defaults have neither the large seasonal cycle nor the long-term rise. Section 3 shows why.

### 3. The rolling reference drives the 1–4 Hz trend

![Reference vs method](figures/ref_test.png)

| Band | Variant | 5–95 % range, pre-dyke | 2015 minus 2014 |
|---|---|---|---|
| 1–2 Hz | stretching, rolling ref (paper) | 0.78 % | +1.54 % |
| 1–2 Hz | wavelet, rolling ref | 0.65 % | +1.36 % |
| 1–2 Hz | stretching, fixed ref | 0.46 % | −0.14 % |
| 1–2 Hz | wavelet, fixed ref (defaults) | 0.34 % | −0.03 % |
| 2–4 Hz | stretching, rolling ref (paper) | 1.40 % | +0.80 % |
| 2–4 Hz | wavelet, rolling ref | 0.79 % | +1.16 % |
| 2–4 Hz | stretching, fixed ref | 0.56 % | −0.12 % |
| 2–4 Hz | wavelet, fixed ref (defaults) | 0.27 % | −0.03 % |

- With the same reference, stretching and wavelet give the same curve. The reference choice matters far more than the method.
- With the rolling reference, dv/v rises by 1–1.5 %, mostly during the eruption, and stays up.
  - With a fixed reference, dv/v is back to about 0 after the eruption, once the coherence recovers.
  - The lasting step is therefore most likely accumulated error in the rebuild, not a velocity change.
  - The paper removed linear trends before and after the dyke, which takes most of it out.
- Before the dyke, the 1–4 Hz seasonal range is 0.8–1.4 % with the rolling reference. With a fixed reference it is 0.3–0.6 %.
  - Part of the paper's high-frequency seasonal amplitude may therefore come from the rolling reference.
  - The seasonal timing is the same with both references: high in winter and spring, low in late summer.
- With the same reference, the wavelet gives 0.6–0.8 of the stretching amplitude.

### Still open

- The paper's month-by-month step (stacks before and after, May excluded).
- The paper's linear detrending, to compare with the MSNoise rebuild.
- The seasonal model: snow water equivalent, air pressure and groundwater, against dv/v per octave with the fixed reference.
  - The paper used HARMONIE-AROME reanalysis and borehole B5704.
- DYN and JONS; the sign at FLAT.
- The 4–16 Hz band at 50 Hz.
