# Hable et al. (2018) — clock errors of the RHUM-RUM land stations, La Réunion

**Full title:** Clock errors in land and ocean bottom seismograms: high-accuracy estimates from multiple-component noise cross-correlations
**DOI:** [10.1093/gji/ggy236](https://doi.org/10.1093/gji/ggy236)
**Journal:** Geophysical Journal International, 214(3), 2014–2034

## Summary

Noise correlations measure station clock errors: an error moves the whole
correlation, a velocity change stretches it. The paper estimates the clocks of
the RHUM-RUM ocean-bottom and land stations. On land, four temporary stations
lost their GPS synchronisation (data-logger software failure): drifts of
0.4–2.9 ms/day and jumps of seconds to minutes. This entry reproduces the land
part, against the OVPF stations the paper uses as references. The ocean-bottom
part is the MSNoise case study `examples/2012_RHUMRUM_Clock`.

## Network & stations

- **YV** (RHUM-RUM): SALA, CBNM, POSS, MAID, HHZ
- **PF** (OVPF, references): CAM, CIL, MAT, MVL, PRO, HDL, HHZ
- **Period:** 2013-01-01 – 2015-06-05, RESIF FDSN, open

## Processing notes

- ZZ, 1 Hz, 0.1–0.4 Hz (paper: 0.05–0.5 Hz, whitened), daily correlations
  kept, 5-day stacks.
- `get_clock(reference=[PF stations])`: per-epoch network inversion; the
  reference check compares the references with each other first.
- `get_clock_jumps(window="full", ref_period=...)`: minute-long jumps are
  larger than the group-velocity window and need the whole correlation.
- Notebook: `notebooks/nb_land_clocks.pct.py`

## Status

| Station | MSNoise | Paper |
|---|---|---|
| SALA | −1.05 s jump 2013-04-02; drift to +0.3 s by Oct 2013; +0.75/−0.7 s jumps Feb–Mar 2015 | ~1 s jump at GPS sync after installation; drift from May 2013; jumps of 0.3–1 s |
| CBNM | flat until mid-2014, +0.12 s by Nov 2014; −1 s excursion Feb–Mar 2015 | drift from late June 2014; 2.3 s jump after reinstallation (Jan 2015) |
| POSS | +0.05 s over 2014 | ~0.5 ms/day from June 2014 |
| MAID | +145 s jump 2014-01-14, 145→146 s over 2014; back to 0 on 2015-02-26 | +2.5 min (Jan 2014), +3.5 min (Feb 2015), back to the initial state late Feb 2015 |

Differences: POSS drift smaller; CBNM's January 2015 jump seen as a −1 s
excursion; MAID's +3.5 min state (5–12 Feb 2015) exceeds the ±300 s
correlation and is not measured.
