# De Plaen et al. (2016) — Piton de la Fournaise, La Réunion

**Full title:** Single-station monitoring of volcanoes using seismic ambient noise  
**DOI:** [10.1002/2016GL070078](https://doi.org/10.1002/2016GL070078)  
**Journal:** Geophysical Research Letters, 43, 8511–8518

## Summary

Introduces and validates the single-station approach (SC + AC) as an alternative to inter-station CC at volcanoes with sparse networks. Applied to Piton de la Fournaise around the June 2014 eruption. SC results match the classical approach; AC is less stable without spectral whitening.

## Network & stations

- **Network:** PF (OVPF/IPGP) — stations CSS, FJS, FOR (broadband 3-component)
- **Available via:** RESIF
- **Period:** 2014-01-01 – 2014-07-31

## Processing notes

- 0.01–8 Hz bandpass, decimate to 20 Hz, clip at 3×RMS (`time_norm_before_whiten: 3`)
- `whitening="C"`: applied only when components differ (SC), not AC
- 4 frequency bands → 4 separate filter/stack/mwcs/dtt lineages
- Pipeline: preprocess → cc → filter × 4 → stack + refstack → mwcs → mwcs_dtt → mwcs_dtt_dvv

## Runs

| File | What | Result (SC 1–2 Hz, pre-eruptive drop) |
|------|------|---------------------------------------|
| `project_paper.yaml` | The paper's processing (classical CC for AC, whitening for SC only, MWCS 10 s / 5 s, 5-day stacks) | FOR −0.32 % (paper ~0.3 %), FJS −0.20, CSS −0.11 % (paper < 0.1 %) |
| `project_recommended.yaml` | Same data, bands and reference; MSNoise 2.0 defaults (PCC for AC, RAMN), MWCS + stretching + WCT, 1-day and 5-day stacks | FOR −0.31 / −0.33 / −0.31 % (MWCS / stretching / WCT) |

- The SC drops do not depend on the CC options; the gain of the recommended
  run is in the autocorrelations: with PCC they track SC at 1–4 Hz (FOR
  −0.30 % at 1–2 Hz), with classical CC most AC days are rejected.
- WCT is weak below 1 Hz with the 5–35 s lag window (few cycles); use MWCS or
  stretching there.
- The FJS and CSS drops are larger than the paper's "< 0.1 %" in both runs
  (an independent stretching check gives −0.26 and −0.14 %): open question.
