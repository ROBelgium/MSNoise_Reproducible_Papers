# Taira & Brenguier (2016) — Lassen Volcanic Center, California

**Full title:** Response of hydrothermal system to stress transients at Lassen Volcanic Center, California, inferred from seismic interferometry with ambient noise  
**DOI:** [10.1186/s40623-016-0538-6](https://doi.org/10.1186/s40623-016-0538-6)  
**Journal:** Earth, Planets and Space, 68, 162

## Summary

Ambient-noise dv/v at Lassen Volcanic Center. The paper reports a drop of
about 0.1 % in the 0.5–0.9 Hz band after the 2014 M6.0 South Napa earthquake,
a plateau of 3–4 months and a slow recovery, interpreted as a response of the
hydrothermal system to dynamic stress; no drop at 0.1–0.9 Hz; a seasonal
signal of about ±0.03 % at 0.3–0.7 Hz.

## Network & stations

- **Network:** NC (NCEDC), LDH (HHZ), LEL, LME (location 02), LRR (EHZ)
- **Period:** 2012-01-01 – 2016-06-30
- Data are decimated to 10 Hz; 6 station pairs, ZZ only (the paper also used ZR/ZT/RZ/TZ).

## Runs

| File | What | Result (0.5–0.9 Hz) |
|------|------|---------------------|
| `project_paper.yaml` | Paper: whitening then one-bit, MWCS 10 s / 1 s, coherence ≥ 0.85, coda ±20–50 s, reference = whole period | step −0.17 ± 0.06 %, τ ≈ 510 d |
| `project_recommended.yaml` | Same data, bands, lag window, reference; MSNoise 2.0 defaults; + stretching, WCT | MWCS −0.17 ± 0.04 %, stretching / WCT −0.13 ± 0.03 % |

Both runs find a larger step than the paper (−0.13 to −0.17 % vs ≈ −0.1 %)
and an exponential recovery with τ ≈ 500 d (paper: log recovery, τ = 250 d).
At 0.1–0.9 Hz the recommended run resolves −0.07 to −0.12 %, the paper run does
not. The seasonal 0.3–0.7 Hz signal is 0.01–0.03 %. Details and figures:
[`report.pdf`](report.pdf).

## Processing notes

- `remove_response: Y`, 0.08–2 Hz, 10 Hz, 30-min windows, 5-day and 30-day moving stacks.
- The recommended run needs `maxlag` 120 s (WCT window at 0.1 Hz) and a 12.5 s MWCS window on the narrow bands (`msnoise config check`).
- Runtime on 2 cores: paper run 84 min, recommended run 105 min.

## Data bundle

Results of the recommended run, dv/v level (network and per-pair dv/v, all
methods and bands): [doi:10.5281/zenodo.25124027](https://doi.org/10.5281/zenodo.25124027).
In Python: `MRP().get_paper("2016_Taira_Lassen").get_project("dvv")`.
