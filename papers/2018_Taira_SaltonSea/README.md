# Taira et al. (2018) — Salton Sea geothermal field, California

**Full title:** Monitoring reservoir response to earthquakes and fluid extraction, Salton Sea geothermal field, California  
**DOI:** [10.1126/sciadv.1701536](https://doi.org/10.1126/sciadv.1701536)  
**Journal:** Science Advances, 4(1), e1701536

## Summary

Ambient-noise dv/v at the Salton Sea geothermal field from borehole geophones
operated by CalEnergy. The paper reports a drop of ~0.25 % after the 2010 Mw 7.2
El Mayor–Cucapah earthquake (larger at lower frequency) with a ~1 year recovery,
~0.1 % after the 2012 Brawley swarm, drops of 0.04–0.05 % during two swarms, and a
long-term increase (+0.04 %/yr at 0.5–2 Hz, +0.017 %/yr at high frequency)
related to fluid extraction and injection.

## Network & stations

- **Network:** EN (CalEnergy), 8 borehole 4.5 Hz geophones (ELM, ENG, HAT, LIN, OBS, RED, SIM, YOU), location 06, EHZ, 100 Hz
- **Access:** SCEDC (waveforms), EarthScope (station metadata) — open
- **Period:** 2007-12-01 – 2014-01-31; 28 ZZ pairs
- The EN StationXML has no poles/zeros: the response is not removed (whitening and one-bit remove the amplitude).

## Runs

| File | What | EMC drop, 0.5–2 Hz (paper −0.25 %) |
|------|------|------------------------------------|
| `project_paper.yaml` | Paper: whitening then one-bit per band, MWCS window = 1 period, coherence > 0.85, coda ±20–40 s, 5-day stacks | −0.08 % |
| `project_recommended.yaml` | Same data, bands, coda window and reference; 2.0 CC and dt/t defaults; MWCS windows from `msnoise config check`; + stretching | MWCS −0.17 %, stretching −0.24 % |

- The paper run reproduces the shape (EMC drop and recovery, Brawley step,
  swarms, 6-year increase, low frequency > high frequency), with amplitudes 2–3×
  smaller. Main cause: the one-period MWCS window (a test with the advised 1.7 s
  window at 1–4 Hz gives −0.28 % instead of −0.06 %).
- In the recommended run, stretching matches the paper's amplitudes at 0.5–2 Hz
  (EMC −0.24 %, Brawley −0.06 %, trend +0.043 %/yr) but shows no frequency
  dependence; MWCS keeps it. Details and figures: [`report.pdf`](report.pdf).
- Both runs stored their results with `netcdf_bitround: 12` (a disk-space
  choice, not in these files): it quantizes stretching dv/v in steps of
  0.012 %.
- Runtime: CC about 9 h on 2 cores with FDSN streaming (SCEDC).
