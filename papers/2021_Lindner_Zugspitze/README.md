# Lindner, Wassermann & Igel (2021) — permafrost on the Zugspitze, one station

**Full title:** Seasonal Freeze-Thaw Cycles and Permafrost Degradation on Mt. Zugspitze (German/Austrian Alps) Revealed by Single-Station Seismic Monitoring
**DOI:** [10.1029/2021GL094659](https://doi.org/10.1029/2021GL094659)
**Journal:** Geophysical Research Letters, 48(18), e2021GL094659

## Summary

BW.ZUGS sits in permafrost rock at the Schneefernerhaus (2650 m), below the
summit of the Zugspitze. Cable cars and the building make noise at 2–8 Hz.
Correlating the station's own components (EN, EZ, NZ) over 15 years
(2006–2021), the paper finds a seasonal velocity change of about 3 %, fast
when the rock is frozen, and a decrease of about 0.1 %/yr, read as
permafrost degradation.

## Network & stations

- **BW** (BayernNetz, LMU, [10.7914/SN/BW](https://doi.org/10.7914/SN/BW)): ZUGS
- Epochs: Mark L4-3D (EH?) 2006-02 – 2017-08; Güralp CMG-3T (HH?) 2017-08 –
  2018-12; Trillium Compact (HH?) from 2019-04, about 60 m away.
- One project per epoch (the channel names and the site change):
  `project_paper_l4.yaml` (2006-02-10 – 2017-08-10) and
  `project_paper_trillium.yaml` (2019-04-10 – 2026-12-18, beyond the paper).

## Processing notes

- Single-station EN, EZ, NZ; 25 Hz; 10-min windows; no response removal (the
  same sensor on both components); 2–8 Hz and sub-bands 2–4 / 4–8 Hz.
- 30-day stacks every 2 days; fixed reference per epoch (2008–2016, 2020–2025).
- Stretching in 0.3–1.5, 1.5–3, 0.3–3 and 3–10 s; wavelet (2–8 Hz, one
  transform) in 0.3–3 and 1–10 s, with dv/v over 2–8 Hz (median, weighted
  median) and 2–3, 3–5, 5–8 Hz (the paper: wavelet cross-spectrum).
- Validated on every second day, 07–13 UTC (cable-car hours); the files use every day, all day.
- Notebook: `notebooks/nb_zugspitze_seasons.pct.py`

## Status

![Seasonal dv/v, stretching, both sensor epochs](figures/zugs_seasonal_stretching.png)
![Wavelet: band aggregations and octaves](figures/zugs_wavelet_octaves.png)

*MSNoise 2.0.0a1.dev, runs of 2026-12-19/20; scripts in `figures/` (paths to adapt). Not the paper's figures: same quantities, our runs.*


- The seasonal cycle is reproduced in both epochs: fast January–April, slow
  June–October.
- Trillium epoch (2019–2026, new site): 2–8 Hz, 0.3–1.5 s, 3.1 % peak-to-peak
  (single pairs up to 3.5 %), trend −0.15 %/yr (−0.07 to −0.18 %/yr across
  windows). Matches the paper's ~3 % and ~−0.1 %/yr.
- L4 epoch (2006–2017): 0.6–1.6 % peak-to-peak (2–8 Hz, 0.3–3 s: 0.8 %); no
  trend (within ±0.03 %/yr). The paper's 15-year trend spans the sensor
  changes and the 2019 move, which separate fixed references cannot bridge.
- The late coda (3–10 s) changes by 0.2–0.3 % only.
- dv/v depends on frequency (wavelet, L4 epoch, 1–10 s): 2–3 Hz 1.8 %,
  3–5 Hz 0.26 %, 5–8 Hz 0.19 % peak-to-peak, in phase; in the early coda
  (0.3–3 s) 2–3 Hz reaches 3.0–3.2 % on EN and NZ, about the paper's 3 %,
  also on the old sensor. Over 2–8 Hz the median gives 0.30 % (stretching
  0.34 %) and the weighted median 0.18 %: its 1/ERR² weights put 90 % of the
  weight on 4–8 Hz.
- MSNoise ≥ #837 writes the dv/v per octave (`dvv_oct` in the per-pair
  file) and the amplitude of each octave over the others (`oct_gain`), and
  logs a "dv/v depends on frequency" warning on the 2–8 Hz sets. Within each
  epoch, 1–10 s: 2–4 Hz varies 2.0–3.9× more than 4–8 Hz (coherence
  0.7–0.9). `dvv_freq_agg: octave` weights both octaves equally.
- Single-station pairs start their lag window at `*_ac_minlag` (5 s by
  default), not `*_minlag`: both are set in these files.
