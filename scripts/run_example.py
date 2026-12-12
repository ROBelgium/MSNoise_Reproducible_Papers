#!/usr/bin/env python3
"""Run an example end to end and compare its network dv/v with the stored
reference (examples/<id>/expected_dvv.csv). Used by the weekly CI for every
example of kind ``test``; needs MSNoise and network access to its FDSN.

    python scripts/run_example.py examples/test_ridgecrest_2sta
    python scripts/run_example.py examples/test_ridgecrest_2sta --update   # rewrite the reference

dv/v in %, per method, CC ZZ, first moving stack. A difference above
TOLERANCE (or a day missing on either side) fails: MSNoise changed a result.
"""
import csv
import pathlib
import subprocess
import sys
import tempfile

import yaml

TOLERANCE = 0.01      # % dv/v
METHODS = ("mwcs_dtt_dvv", "stretching_dvv", "wavelet_dtt_dvv")


def msnoise(*args, cwd):
    print("$ msnoise", " ".join(args), flush=True)
    r = subprocess.run(["msnoise", *args], cwd=cwd, text=True,
                       stdin=subprocess.DEVNULL)
    if r.returncode:
        sys.exit(f"msnoise {' '.join(args)} failed ({r.returncode})")


def run(example: pathlib.Path, work: pathlib.Path) -> dict:
    meta = yaml.safe_load((example / "meta.yaml").read_text())
    project = example / meta["projects"][0]["file"]
    msnoise("db", "init", "--from-yaml", str(project.resolve()), "-y", cwd=work)
    msnoise("utils", "download", cwd=work)
    msnoise("scan-archive", "--init", cwd=work)
    msnoise("new-jobs", "--init", cwd=work)
    msnoise("-t", "2", "utils", "run-workflow", cwd=work)
    code = (
        "import csv, sys\n"
        "from msnoise.core.db import connect\n"
        "from msnoise.results import MSNoiseResult\n"
        "db = connect(); w = csv.writer(sys.stdout)\n"
        f"for cat in {METHODS!r}:\n"
        "    for r in MSNoiseResult.list(db, cat):\n"
        "        ms = tuple(r.params.stack.mov_stack[0])\n"
        "        ds = r.get_dvv(pair_type='CC', components='ZZ', mov_stack=ms)\n"
        "        for t, v in ds['mean'].to_series().items():\n"
        "            w.writerow([cat, t.strftime('%Y-%m-%d'), f'{v:.4f}'])\n"
    )
    out = subprocess.run([sys.executable, "-c", code], cwd=work, text=True,
                         capture_output=True, check=True).stdout
    return {(m, d): float(v) for m, d, v in csv.reader(out.splitlines())}


def main():
    example = pathlib.Path(sys.argv[1])
    expected_file = example / "expected_dvv.csv"
    with tempfile.TemporaryDirectory() as tmp:
        got = run(example, pathlib.Path(tmp))
    if "--update" in sys.argv:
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
