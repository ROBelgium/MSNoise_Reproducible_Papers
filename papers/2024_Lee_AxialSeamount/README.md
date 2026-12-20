# Lee et al. (2024) — Axial Seamount, dv/v through the inflation cycle

**Full title:** Relative seismic velocity variations at Axial Seamount observed with ambient seismic noise capture transition point in volcanic inflation
**DOI:** [10.1029/2024GL108883](https://doi.org/10.1029/2024GL108883) — Geophys. Res. Lett., 51, e2024GL108883
**Authors:** S. Lee, Y. J. Tan, J. B. Russell, M. Tolstoy, F. Waldhauser

## Summary

Axial Seamount (Juan de Fuca Ridge) has reinflated since its 2015 eruption.
The paper correlates 7 years of noise (2015-09 → 2023-01) between 5 cabled
short-period OBS of the OOI array with MSNoise 1.x. Its findings:
- in the main band (1–2 Hz), dv/v decreases during inflation (−0.3 to −0.05 %/yr in 2016–2018);
- this turns into a slight increase (+0.01 to +0.06 %/yr) from 2019;
- the paper reads this as a transition in how the edifice deforms, also seen in
  the inflation rate;
- small increases appear during 8 short deflation events.

## Network & stations

![Stations](figures/stations.png)

- **OO** (Ocean Observatories Initiative, cabled array), EarthScope.
- Stations: AXAS1, AXAS2, AXEC1, AXEC3, AXID1 (CMG-6TF), about 1,500 m deep. The
  broadbands are not used, as in the paper.
- Each sensor has EHZ (200 Hz), SHZ (40 Hz), MHZ (8 Hz) and LHZ (1 Hz).
  - Here: **MHZ**, about 95 % of days at all 5 stations, one channel throughout.
  - The download is ~0.8 MB per station-day (11 GB in total).

## Processing notes

- Both projects:
  - ZZ (the paper does not give the components), 8 Hz, 30-min windows, lags ±120 s;
  - daily CCFs, 14-day moving stacks, reference 2016-01-01 → 2023-01-01;
  - MWCS 12 s windows, 4 s step, in 3 bands: 0.1–1, 1–2 and 2–3.9 Hz (2–4 Hz in the paper, cut at Nyquist);
  - dt/t: dynamic lag (distance / 1 km/s) plus a 25 s window, both sides, coherence ≥ 0.65,
    error ≤ 0.15 cycle (the paper's 0.1 s at 1.5 Hz).
- `project_paper.yaml`: one-bit before the whitening, as in the paper.
- `project_recommended.yaml`:
  - MSNoise default normalisation (3×RMS clipping before the whitening,
    running absolute mean per band after it);
  - plus one wavelet transform over 0.1–3.9 Hz, dv/v per octave (`dvv_freq_agg: octave`).
- `preprocess_store: N`: storing would take ~37 GB.
- Response not removed: the same sensor model at every station.
- Notebook: `notebooks/nb_inflation.pct.py` (yearly medians, slopes before
  and after the transition, wavelet octaves, clock check).

## Status

![Paper settings vs MSNoise defaults](figures/axial_compare.png)
![Clock check](figures/axial_clock.png)

*Both figures: MSNoise 2.0.0a1.dev (master after #841), run 2026-12-20; `figures/make_figures.py`.
They show the same quantities as the paper from our runs, not the paper's figures.*

- **Validated (shape and transition).** In both projects, 1–2 Hz dv/v is about
  +0.25 % in 2016, falls to −0.12 % by early 2019, then stays flat or rises slightly:

  | 1–2 Hz | 2016 → mid-2018 | 2019 → 2022 | yearly medians 2016 … 2022 (%) | pairs used |
  |---|---|---|---|---|
  | paper settings | −0.07 %/yr | +0.00 %/yr | +0.23 +0.21 0.00 −0.11 −0.15 −0.08 −0.11 | median 3 of 10 |
  | MSNoise defaults | −0.11 %/yr | +0.01 %/yr | +0.26 +0.15 0.00 −0.12 −0.10 −0.09 −0.09 | ~10 of 10 after mid-2017 |

  - Slopes are within the paper's range (−0.3 to −0.05 %/yr), at its low end.
- **One-bit before band-pass costs pairs.** With the paper's settings, few
  pairs pass coherence 0.65 at 1–2 Hz; those that do follow a yearly cycle, with
  almost none before mid-2016. MSNoise defaults keep all 10 pairs and give the
  same curve with less scatter. `msnoise config check` warns about one-bit before whitening.
- **0.1–1 Hz:** no trend, a yearly cycle of ±0.1–0.15 %.
- **2–3.9 Hz MWCS:** no values. The 8 Hz MHZ channel has little coherent energy above 3 Hz.
  Use SHZ (40 Hz) to test the paper's 2–4 Hz band.
- **Wavelet per octave (defaults):**
  - 0.9–1.9 Hz: +0.37 % (2016) → −0.25 % (early 2019) → −0.08 % (2023),
    i.e. −0.17 %/yr, then +0.03 %/yr;
  - 1.9–3.9 Hz: the same shape, half the amplitude. It is measurable here,
    where MWCS gives nothing;
  - 0.4–0.9 Hz: weak; below 0.4 Hz: no trend;
  - the octave diagnostic flags the change as frequency-dependent, strongest at 1–2 Hz.
- **Clock check: no error.**
  - Drift on the 14-day stacks: −0.007 to +0.006 ms/day at 0.1–1 Hz, at most 0.015 ms/day at 1–2 Hz.
  - No jumps above 50 ms (0.1–1 Hz) or 20 ms (1–2 Hz).
  - 60-day medians stay within ±40 ms (under half a sample) and are not coherent between bands.
  - The clock series are computed in the notebook; `make_figures.py` plots them
    from `clock.pkl` in the paper run folder.
- **Not done, open to anyone:**
  - the 8 deflation events, which need the BPR dates (Chadwick et al. 2022);
  - the comparison with the inflation rate;
  - SHZ for 2–4 Hz.
