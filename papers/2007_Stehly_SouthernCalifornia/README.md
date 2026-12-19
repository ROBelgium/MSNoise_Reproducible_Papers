# Stehly, Campillo & Shapiro (2007) — instrumental time-shifts in Southern California

**Full title:** Traveltime measurements from noise correlation: stability and detection of instrumental time-shifts
**DOI:** [10.1111/j.1365-246X.2007.03492.x](https://doi.org/10.1111/j.1365-246X.2007.03492.x)
**Journal:** Geophysical Journal International, 171(1), 223–230

## Summary

Travel times measured on noise correlations are stable to a few tenths of a
percent over years, except where an instrument's timing fails: then the
whole correlation moves. The paper finds such time-shifts at the Goldstone
station GSC in 1992 (2.1–2.4 s) and 1994, with PAS and PFO as partners.

## Network & stations

- **CI** (SCSN, at IRIS): GSC, PAS, PFO, BHZ (20 Hz)
- **Period:** 1991-01-01 – 1996-12-31, open

## Processing notes

- ZZ, resampled to 1 Hz, 0.05–0.2 Hz; daily correlations kept, 10-day stacks
  every 5 days.
- `get_clock_jumps("CI.GSC.--", window="full")` on the daily correlations;
  `get_clock(reference=["CI.PAS"])` on the stacks.
- Notebook: `notebooks/nb_gsc_clock.pct.py`

## Status

- GSC 1992: the clock ramps from 0 to +1.9–2.0 s between late March and early
  June 1992, and is back near zero after a data gap in July (about 25 ms/day). Paper: a 2.1–2.4 s peak in 1992.
- GSC 1994: +1.0 s step from 23 March to 1 April 1994. Paper: minor 1994 peak.
- Early 1991: ±0.6 s offsets; PFO: no jump.
- `detect_steps` finds the 1994 step but not the 1992 ramp (a drift episode,
  not a step); the `get_clock` series shows it.
