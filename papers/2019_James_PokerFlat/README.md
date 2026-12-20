# James et al. (2019) — permafrost and the active layer, Poker Flat, Alaska

**Full title:** Insights into permafrost and seasonal active-layer dynamics from ambient seismic noise monitoring
**DOI:** [10.1029/2019JF005051](https://doi.org/10.1029/2019JF005051) — J. Geophys. Res. Earth Surface, 124(7), 1798–1816
**Authors:** S. R. James, H. A. Knox, R. E. Abbott, M. P. Panning, E. J. Screaton
**Companion:** the method paper, James et al. (2017, GRL): [`2017_James_PokerFlat`](../2017_James_PokerFlat/)

## Summary

The same seven buried posthole sensors as the 2017 paper (2013–2015). The
2019 paper measures dv/v in 18 bands from 3 to 30 Hz with MSNoise 1.x (MWCS,
each 2-, 5- or 10-day stack against the adjacent previous one, measurements
accumulated with a linear drift correction), reports up to −6 % in Aug/Sep
2014 at 12 and 15 Hz (5-day stacks) and +3 % / −8 % seasonally, and inverts
the frequency dependence for depth (Bayesian, 2-D; not reproduced here).

## Network & stations

![Stations](figures/stations.png)


- **7J** (2013–2015, [10.7914/SN/7J_2013](https://doi.org/10.7914/SN/7J_2013)), EarthScope.
- **Channels in the archive (checked Dec 2026, one 10-min window every 5 days):**
  HHZ only from mid-2014 (R1B, R2B) or Dec 2014 (CE1, R1C, R2C); R1A and
  R2A have no HHZ before late 2014. **HHE is continuous Sep 2013 – Feb 2015 at
  all seven stations** (HHN at R1A, R2A, R2B in 2013). HHE is not a
  mislabelled vertical (3–20 Hz correlation with HHZ −0.45 to +0.30).
  Checked too: every quality code (B, D, R, Q, M: identical, only M exists),
  no other channel or location code (only HH[ZNE], location 00), no other
  network for these stations (the nearby YE PIC1–4 are a different vault test).
  Days also have gaps within them: coverage above is from one 10-min window
  every 5 days.
- So with ZZ (this file) the paper pair CE1:R2C has no 2014 summer; only
  R1B–R2B covers it. **Not done here, open to anyone:** the same recipe on EE
  (`components_to_compute: "EE"`, channels `HHE`), Sep 2013 – Feb 2015, all
  stations. Which component the paper used should be checked with the authors.
- Channel-level coordinates are 0,0 in the metadata; the lag windows are static.

## Processing notes

- ZZ, 125 Hz, 1–50 Hz, 30-min windows, 3×RMS clipping, whitening.
- 18 filters, centres 3, 4, …, 15, 17, 19, 22, 25, 30 Hz, ±10 % (the paper
  gives no list: assumed).
- Stacks 2, 5, 10 days. References: adjacent stacks `-2D/-2D`, `-5D/-5D`,
  `-10D/-10D` (`refstack_1..3`, reconstructed by MSNoise, no drift
  correction) and a fixed winter reference 15 Dec 2014 – 31 Jan 2015
  (`refstack_4`; Jan 2014 has no HHZ).
- MWCS per band: windows of 15 cycles (≤ 2.4 s), window centres 0.2–2.0 s,
  both sides, coherence ≥ 0.8.
- Each adjacent reference runs on its own stack only (`refstack_N: after:
  [filters…, stack_N]`; MSNoise ≥ #841). Older versions also computed the
  mismatched combinations (e.g. `-5D` on 10-day stacks): read
  `stack_N/refstack_N` and `refstack_4`.
- Notebook: `notebooks/nb_bands.pct.py` (thaw, band × stack table, freeze-back vs fixed reference).
- `msnoise config check` flags the 3–5 Hz bands: a ±10 % band in a window
  that fits 0.2–2.0 s holds 1.4–2.4 independent frequencies (cycle skips,
  dv/v biased low). This applies to the paper's set-up too.

## Status

![Channels at EarthScope](figures/jam19_channels.png)
![dv/v per band](figures/jam19_bands.png)
![Band by band, R1B-R2B](figures/jam19_heatmap.png)

*MSNoise 2.0.0a1.dev (master after #839), run 2026-12-20; `figures/make_figures.py`
(paths to adapt). Not the paper's figures: same quantities, our run.*


- Not validated (partial archive, see above).
- Direction of the seasonal cycle reproduced:
  - thaw on R1B–R2B, June → September: −9 to −19 % at 7–8 Hz and −13 to
    −15 % at 12 Hz (5- and 10-day stacks);
  - freeze-back on R2B–R2C, September → January/February: +8 to +34 % at
    6–8 and 13–15 Hz.
- Band-by-band amplitudes not reproduced: with ±10 % bands and adjacent
  references chained over months, the swings (10–34 %) change sign between
  neighbouring bands (15 Hz opposite to 12 Hz) and are of the order of the
  errors (3–15 %). The paper's "up to −6 % at 12 and 15 Hz" is not
  confirmed band by band.
- Against the fixed winter reference, MWCS gives no September value in 12 of
  18 bands (cycle skips), as the paper says.
- Ideas for whoever continues: EE as above; combine neighbouring bands
  (e.g. 6–9 and 12–17 Hz) with error weights; stretching on the same bands.
