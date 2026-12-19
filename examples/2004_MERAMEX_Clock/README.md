# MERAMEX 2004 — screening a temporary network for timing failures

Case study (no published clock study on these data). Temporary stations are
where timing fails most often (GPS antennas, power, firmware): noise
correlations can screen a whole network for it.

## Data

- **Network:** Z6 (MERAMEX, U. Kiel / GFZ Potsdam), GEOFON FDSN, open
- **Stations:** the 33 stations within 45 km of Merapi (mostly 1 Hz L4-3D,
  a few broadband), HHZ
- **Period:** 2004-05-01 – 2004-10-07

## What it shows

- `get_clock` without reference (network mean held at zero) on 5-day stacks,
  then `get_clock_jumps` on the daily correlations of the suspects.
- **CHB**: from 30 June to 23 July 2004 its daily correlations shift
  erratically by ±1–3 s, normal before and after: a timing failure rather
  than a drift.
- Independent check: P arrivals of earthquakes (M ≥ 5, 2–95°) at CHB minus
  its five nearest stations scatter from −8.5 to +4.5 s in July and are stable
  (−0.5 to −1.9 s, the station term) from 29 July. Caveat: one or two usable
  neighbours per July event; the miniSEED carries no timing-quality flags.
- AI4, AH5, DI1: excursions of 0.1–0.6 s on the stacks, not confirmed on
  the daily correlations.

## Run

```bash
mkdir mx && cd mx
msnoise db init --from-yaml path/to/examples/2004_MERAMEX_Clock/project_recommended.yaml
msnoise utils run-workflow
```

```python
from msnoise.core.db import connect
from msnoise.results import MSNoiseResult
r = MSNoiseResult.from_names(connect(), ["preprocess_1", "cc_1", "filter_1", "stack_1"])
clk = r.get_clock(components=["ZZ"], mov_stack=("5D", "1D"), fmin=0.1, fmax=0.4,
                  vmin=0.5, vmax=4.0, reference=None)
j = r.get_clock_jumps("Z6.CHB.--", components=("ZZ",), fmin=0.1, fmax=0.4,
                      vmin=0.5, vmax=4.0, min_lag=3, threshold=0.1, min_cc=0.3)
```
