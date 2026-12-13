#!/usr/bin/env python3
"""Run an example end to end and compare its network dv/v with the stored
reference (examples/<id>/expected_dvv.csv). Used by the weekly CI for every
example of kind ``test``; needs MSNoise and network access to its FDSN.

    python scripts/run_example.py examples/test_ridgecrest_2sta
    python scripts/run_example.py examples/test_ridgecrest_2sta --update   # rewrite the reference

dv/v in %, per method, CC ZZ, first moving stack. A difference above
TOLERANCE (or a day missing on either side) fails: MSNoise changed a result.
"""
import contextlib
import csv
import pathlib
import sys
import tempfile

import yaml
from msnoise.project import MSNoiseProject

TOLERANCE = 0.01      # % dv/v
METHODS = ("mwcs_dtt_dvv", "stretching_dvv", "wavelet_dtt_dvv")


def run(example: pathlib.Path, work: pathlib.Path) -> dict:
    meta = yaml.safe_load((example / "meta.yaml").read_text())
    project = example / meta["projects"][0]["file"]
    p = MSNoiseProject.create(work / "project", from_yaml=project, init=False)
    print(p.run("utils download"), flush=True)
    p.scan_archive(init=True)
    p.new_jobs(init=True)
    print(p.run("-t 2 utils run-workflow"), flush=True)
    out = {}
    with contextlib.chdir(p.project_dir):     # the output folder is relative
        for cat in METHODS:
            for r in p.list(cat):
                ms = tuple(r.params.stack.mov_stack[0])
                ds = r.get_dvv(pair_type="CC", components="ZZ", mov_stack=ms)
                for t, v in ds["mean"].to_series().items():
                    out[(cat, t.strftime("%Y-%m-%d"))] = round(float(v), 4)
    return out


def main():
    example = pathlib.Path(sys.argv[1])
    expected_file = example / "expected_dvv.csv"
    with tempfile.TemporaryDirectory() as tmp:
        got = run(example, pathlib.Path(tmp))
    if "--update" in sys.argv:
        if not got:
            sys.exit("no dv/v value: reference not rewritten")
        with open(expected_file, "w", newline="") as fh:
            w = csv.writer(fh)
            w.writerow(["method", "day", "dvv_percent"])
            for (m, d), v in sorted(got.items()):
                w.writerow([m, d, f"{v:.4f}"])
        print(f"Written {expected_file} ({len(got)} values)")
        return
    with open(expected_file) as fh:
        want = {(r["method"], r["day"]): float(r["dvv_percent"]) for r in csv.DictReader(fh)}
    bad = [f"missing {k}" for k in sorted(want.keys() - got.keys())]
    bad += [f"new {k}" for k in sorted(got.keys() - want.keys())]
    bad += [f"{k}: {got[k]:+.4f} % (expected {want[k]:+.4f})"
            for k in sorted(want.keys() & got.keys())
            if abs(got[k] - want[k]) > TOLERANCE]
    print(f"{len(got)} values, {len(bad)} differences (tolerance {TOLERANCE} %)")
    for b in bad:
        print("  " + b)
    sys.exit(1 if bad else 0)


if __name__ == "__main__":
    main()
