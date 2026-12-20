# James et al. (2017, 2019) — permafrost active layer, Poker Flat, Alaska

**Full title (2017):** Improved moving window cross-spectral analysis for resolving large temporal seismic velocity changes in permafrost
**DOI:** [10.1002/2016GL072468](https://doi.org/10.1002/2016GL072468) — Geophysical Research Letters, 44(9), 4018–4026
**Companion (2019):** James, Knox, Abbott, Panning & Screaton, *Insights into permafrost and seasonal active-layer dynamics from ambient seismic noise monitoring*, JGR Earth Surface 124, [10.1029/2019JF005051](https://doi.org/10.1029/2019JF005051) — reproduced in [`2019_James_PokerFlat`](../2019_James_PokerFlat/)

## Summary

Seven Trillium Compact Posthole sensors buried in the active layer and the
upper permafrost at Poker Flat, 30–80 m apart, 2013–2015. Thawing lowers the
seismic velocity of the soil so much that correlations measured against a
fixed winter reference cycle-skip. The papers measure each 10-day stack
against the adjacent previous stack, sum the measurements, and correct a
positive drift with a linear fit: a 5–10 % summer drop at 13–17 Hz (2017),
+3 % / −8 % seasonal (2019). (The "> 75 %" of the 2017 abstract is the
contrast of frozen and thawed soil velocities, not a measured dv/v.)

## Network & stations

![Stations](figures/stations.png)


- **7J** (2013–2015, [10.7914/SN/7J_2013](https://doi.org/10.7914/SN/7J_2013)), HHZ at EarthScope.
- **Channels in the archive (checked Dec 2026):** HHZ only from mid-2014
  (R1B, R2B) or Dec 2014 (CE1, R1C, R2C), R1A/R2A late 2014, R2A none here;
  **HHE is continuous Sep 2013 – Feb 2015 at all stations** (a real
  horizontal, not a mislabelled vertical). With ZZ the paper pair CE1:R2C has
  no 2014 data, so the 2017 figure cannot be rebuilt on ZZ. Not done here:
  the same recipe on EE (see [`2019_James_PokerFlat`](../2019_James_PokerFlat/)).
- Channel-level coordinates are 0,0 in the metadata; the lag windows are static.

## Processing notes

- ZZ, 50 Hz, 30-min windows, 3×RMS clipping; 13–17 Hz (paper) and 5–10 Hz.
- 10-day stacks every day. References: fixed 15 Dec 2014 – 31 Jan 2015
  (`refstack_1`) and Nov 2014 (`refstack_3`, the only refrozen period shared
  by R1B–R2B); rolling `-20D/-10D` (`refstack_2`) and the adjacent stack
  `-10D/-10D` (`refstack_4`, the papers' measurement), reconstructed.
- MWCS (1 s windows, lags 0.2–1.7 s, as the paper) and stretching (±30 %).
- Notebook: `notebooks/nb_freeze_back.pct.py` — fixed reference vs the
  papers' accumulation (Σm/M + linear drift correction) vs MSNoise
  reconstruction, on the same measurements.

## Status

![Freeze-back: fixed reference vs accumulation vs MSNoise reconstruction](figures/james2017_freeze_back.png)

*MSNoise 2.0.0a1.dev, runs of 2026-12-19/20; scripts in `figures/` (paths to adapt). Not the paper's figures: same quantities, our runs.*


- R2B–R2C 5–10 Hz, Sep 2014 → Mar 2015: −11 % → +2 % with a fixed reference
  (stretching and MWCS agree), consistent with the 2019 amplitudes.
- The MSNoise reconstruction of the adjacent-stack measurements follows the
  fixed reference within ~1 %, with no drift correction. The accumulation
  recovers 9–10 % of the 13 % before correction. Accumulating does not
  inflate the amplitude on these data.
- 13–17 Hz: the fixed-reference MWCS cycle-skips (as the paper says); R1B–R2B
  summer 2014 ≤ ±1–2 % (stretching), smaller than the 2017 5–10 % but on
  another pair.
- With the adjacent stack as reference, every missing row breaks the chain;
  MSNoise ≥ #835 links across those breaks (before: ranges of 30–250 % on
  13–17 Hz MWCS).
