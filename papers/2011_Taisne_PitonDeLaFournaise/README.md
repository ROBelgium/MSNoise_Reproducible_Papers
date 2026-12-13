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

Run with MSNoise 2.0 (8 stations, 3 days, 6 min). Against the paper:

- Figure 2: same intensities (swarm peak 3–4 × 10⁻⁶ m/s at UV05 and FLR,
  tremor ≈ 8–9 × 10⁻⁶ at UV05, ≈ 1 × 10⁻⁶ at FLR); UV05/FLR ≈ 1 until 09:00,
  then rising to ≈ 8 at the eruption, as in the paper.
- Figure 3a: the five pairs follow the paper (UV05 pairs to 8–10, UV11/FJS
  ≈ 5, UV11/FLR ≈ 4 after the eruption).
- Figure 4: the source stays at the bottom of the grid until ~09:25, then
  rises to the surface by ~09:35 (paper: migration from 09:00–09:25, more
  gradual, arrest around 10:00); final position E 366.3, N 7649.9 km for the
  fissure at 366.0, 7650.0.

Differences: site terms from the first phase of the swarm (the paper's coda
amplification factors are not published), so ratios ≈ 1 then by
construction; ratios hidden between ~09:45 and 10:10 where FLR is below twice
the background.
