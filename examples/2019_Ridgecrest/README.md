# Ridgecrest 2019 — dv/v across a large earthquake

Case study (not a paper reproduction). Same case as the MSNoise documentation
recipe "dv/v across a large earthquake".

## Data

- **Network:** CI (SCEDC), stations CLC, JRC2, SLA, TOW2, WRC2 (BHZ), 10–50 km from the rupture
- **Period:** 2019-06-20 – 2019-10-31 (M6.4 on July 4, M7.1 on July 6)
- **Access:** SCEDC FDSN, open

## What it shows

- After the M7.1 the daily CCFs no longer look like the pre-event reference
  (correlation 0.6–0.8 before, about 0 after): the aftershocks replace the noise source.
- dv/v is measured against a late reference (October), set as a second
  `refstack` config set, each with its own dv/v steps.
- WCT vs the October reference: −0.7 % mid-July, recovering by early August.
  Against the pre-event reference: −1.3 %, then −0.4/−0.5 %. The offset
  (~0.45 %) is the difference between the two references.
- Even in October the stacks correlate with the pre-event reference at only
  0.1–0.15: the wavefield has not returned to its pre-event state.

## Run

```bash
mkdir rc && cd rc
msnoise db init --from-yaml path/to/examples/2019_Ridgecrest/project_recommended.yaml
msnoise utils run-workflow
```

CLC misses about 42 days at SCEDC: the set of pairs changes with time.
