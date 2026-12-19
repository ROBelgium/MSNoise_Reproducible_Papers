# RHUM-RUM 2012–2013 — clock errors of ocean-bottom and land stations

Case study (not a paper reproduction), used by the MSNoise notebook
"Clock errors from noise: ocean-bottom and land stations" (`nb_case_obs_clock`).
The clock errors of this experiment were published by Hable et al. (2018,
GJI 214, doi:10.1093/gji/ggy236) with other processing and land references.

## Data

- **Network:** YV (RHUM-RUM, doi:10.15778/RESIF.YV2011), RESIF FDSN, open
- **Stations:** land ETAN, SGIL, STPI (HH?, GPS references), MAID (HH?);
  OBS RR05, RR06, RR07, RR17, RR25 (BH?, hydrophone not used)
- **Period:** 2012-10-06 – 2013-11-04

## What it shows

- **OBS drift.** RR06 (clock not corrected in the archive) drifts by about
  1.1 ms/day; the skew-corrected OBS stay flat.
- **OBS jump.** RR07 jumps by about −0.9 s on 2013-06-08, located to the day
  on the daily correlations (`get_clock_jumps`).
- **Land station losing its GPS timing.** The reference check (`get_clock`)
  compares the land stations with each other: MAID is flat until mid-June
  2013, then drifts at about 1.5 ms/day, and is estimated as an unknown.
- Clock error and velocity change are separated by the two sides of the
  correlations: a clock error moves both the same way.

## Run

```bash
mkdir rr && cd rr
msnoise db init --from-yaml path/to/examples/2012_RHUMRUM_Clock/project_recommended.yaml
msnoise utils run-workflow
```

```python
from msnoise.core.db import connect
from msnoise.results import MSNoiseResult
r = MSNoiseResult.from_names(connect(), ["preprocess_1", "cc_1", "filter_1", "stack_1"])
j = r.get_clock_jumps("YV.RR07.00")
clk = r.get_clock(mov_stack=("10D", "5D"), fmin=0.05, fmax=0.3, vmin=1.0, vmax=4.5,
                  reference=["YV.ETAN.00", "YV.SGIL.00", "YV.STPI.00", "YV.MAID.00"],
                  jumps={"RR07": [str(t)[:10] for t, _ in j["jumps"]]})
```

## Bundles

`cc` (daily correlations, ~35 MB) and `stack` (10-day stacks, ~7 MB).
