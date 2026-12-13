#!/usr/bin/env python3
"""Run `msnoise db init --tech 1 -y --from-yaml` (msnoise.project.run_cli) for
every project*.yaml found under papers/ and examples/. Used by CI and can be run locally too:

    python scripts/check_projects.py
    python scripts/check_projects.py papers/2024_Yates_RuapehuSnow/project_paper.yaml
"""
import pathlib
import sys
import tempfile

from msnoise.project import run_cli

root = pathlib.Path(__file__).parent.parent

if len(sys.argv) > 1:
    yamls = [pathlib.Path(a) for a in sys.argv[1:]]
else:
    yamls = sorted(root.glob("papers/**/project*.yaml")) + sorted(root.glob("examples/**/project*.yaml"))

if not yamls:
    print("No project*.yaml files found.")
    sys.exit(1)

SEP = "─" * 60


failures  = []
all_warns = []

for yaml_path in yamls:
    print(f"\n{SEP}")
    print(f"  {yaml_path}")
    print(SEP, flush=True)

    with tempfile.TemporaryDirectory() as tmpdir:
        try:
            out, ok = run_cli(tmpdir, "db", "init", "--tech", "1", "-y",
                              "--from-yaml", str(yaml_path.resolve())), True
        except RuntimeError as e:
            out, ok = str(e), False
    lines = out.splitlines()
    for line in lines:
        print(f"  {line}")
    warns = [line for line in lines if "WARNING" in line or line.startswith("Warning:")]
    if warns:
        all_warns.append((str(yaml_path), warns))
    if not ok:
        print("\n  ✖  FAILED")
        for line in [x for x in lines if x.strip()][-5:]:
            print(f"     {line}")
        failures.append(str(yaml_path))
    else:
        print("\n  ✔  OK")

# ── Summary ──────────────────────────────────────────────────────────────────
print(f"\n{'═' * 60}")
print(f"  Results: {len(yamls)} file(s) tested")

if all_warns:
    print(f"\n  Warnings ({sum(len(w) for _, w in all_warns)} total):")
    for path, warns in all_warns:
        print(f"    {path}: {len(warns)} warning(s)")
        for w in warns:
            msg = w.split("WARNING")[-1].lstrip(":msnoise.core.config").lstrip(":")
            print(f"      · {msg.strip()}")

if failures:
    print(f"\n  Failures ({len(failures)}):")
    for f in failures:
        print(f"    ✖  {f}")
    sys.exit(1)
else:
    print(f"\n  All passed ✔")
