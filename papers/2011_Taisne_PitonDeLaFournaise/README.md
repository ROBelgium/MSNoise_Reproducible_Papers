# Taisne et al. (2011) — Piton de la Fournaise, La Réunion

**Full title:** Imaging the dynamics of magma propagation using radiated seismic intensity  
**DOI:** [10.1029/2010GL046068](https://doi.org/10.1029/2010GL046068)  
**Journal:** Geophysical Research Letters, 38, L04304

## Summary

Seismic Amplitude Ratio Analysis (SARA): during the swarm that precedes an
eruption, the ratio of the seismic intensity recorded at two stations depends
on where the swarm is, not on its strength. The ratios between station pairs
follow the dike as it propagates towards the surface, before the eruptive
fissure opens. Applied to the 2 January 2010 eruption.

## Network & stations

- **Network:** YA (UnderVolc + OVPF stations, IPGP), 100 Hz, at RESIF
- **Stations (draft):** FJS, FLR, FOR, RVL, SNE (CMG-3ESPC / CMG-40) and the
  summit UnderVolc stations UV05, UV11, UV12
- **Period:** 2010-01-01 – 2010-01-03

## Processing notes

- MSNoise `amplitude` step only (no cross-correlation): response removed
  (m/s), 5–15 Hz envelope, 1-s blocks
- SARA is computed when read: `MSNoiseResult.get_sara_ratio(A, B, "5-15",
  window=...)`; the paper corrects site amplification with coda waves, here
  `site_terms=` (to fill) or `normalise="median"` over a quiet period
- Notebook: `notebooks/nb_sara.pct.py`

## Status

Draft, not validated against the paper. First run (8 stations, 3 days, 7 min):
swarm about 08:00–09:40 UTC on 2 January 2010, quiet until the eruption
tremor about 10:20 UTC; the site-corrected ratios drift during the swarm and
settle with the tremor, UV05 (Dolomieu south-west) the strongest.

To check against the paper: the stations, the smoothing window of the
intensities, the coda site-amplification correction, the swarm times, and
the location of the dike from the ratios (Q = 170, β = 1700 m/s, f = 10 Hz).
