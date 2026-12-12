# Test — 2 stations, 8 days (Ridgecrest 2019, before the earthquakes)

Small end-to-end test of MSNoise on real data: CI.JRC2 and CI.TOW2 (BHZ,
SCEDC), 2019-06-20 – 2019-06-27, 0.5–2 Hz, MSNoise defaults; MWCS,
stretching and WCT against a reference over the same 8 days.

- Download 59 MB, workflow about 1 min (`-t 2`).
- `expected_dvv.csv`: network dv/v (%, CC ZZ, 1-day stacks) per method and day.
  The weekly CI runs `scripts/run_example.py` and fails when MSNoise master
  gives a value more than 0.01 % away, or a day more or less.
- After an intended change of results: `python scripts/run_example.py
  examples/test_ridgecrest_2sta --update`, and say why in the PR.
