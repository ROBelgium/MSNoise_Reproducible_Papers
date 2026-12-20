#!/usr/bin/env python3
"""Validate the registry: schemas of registry.yaml, every meta.yaml,
bundle_pointer.yaml and project*.yaml, and the folder layout of papers/ and
examples/. Used by CI and locally:

    python scripts/validate_repo.py            # registry, meta, folders
    python scripts/validate_repo.py --projects # also project*.yaml (needs
                                               # _schema/project.schema.yaml
                                               # from generate_project_schema.py)
"""
import pathlib
import sys

import jsonschema
import yaml

ROOT = pathlib.Path(__file__).parent.parent
SCHEMA = ROOT / "_schema"


def load(path):
    return yaml.safe_load(pathlib.Path(path).read_text(encoding="utf-8"))


def schema(name):
    """Load a schema; inline the shared projects list schema."""
    s = load(SCHEMA / name)
    s.pop("$schema", None)
    projects = load(SCHEMA / "projects.schema.yaml")
    projects.pop("$schema", None)

    def inline(node):
        if isinstance(node, dict):
            if node.get("$ref") == "projects.schema.yaml":
                return projects
            return {k: inline(v) for k, v in node.items()}
        if isinstance(node, list):
            return [inline(v) for v in node]
        return node
    return inline(s)


errors = []


def check(data, schema_name, label):
    try:
        s = schema(schema_name)
        # format: date etc. are only checked with a format checker
        jsonschema.validate(data, s, format_checker=jsonschema.validators.validator_for(s).FORMAT_CHECKER)
        print(f"  OK  {label}")
    except jsonschema.ValidationError as e:
        errors.append(f"{label}: {list(e.path)} {e.message[:160]}")
        print(f"  FAIL {label}: {list(e.path)} {e.message[:160]}")


registry = load(ROOT / "registry.yaml")
check(registry, "registry.schema.yaml", "registry.yaml")
for kind in ("papers", "examples"):
    seen = [p["id"] for p in registry.get(kind) or []]
    for x in sorted({i for i in seen if seen.count(i) > 1}):
        errors.append(f"registry.yaml: {kind} id {x} listed twice")

KINDS = {"papers": ("meta.schema.yaml", ("README.md", "citation.bib", "meta.yaml")),
         "examples": ("example_meta.schema.yaml", ("README.md", "meta.yaml"))}

for kind, (meta_schema, required) in KINDS.items():
    root = ROOT / kind
    folders = {d.name for d in root.iterdir() if d.is_dir()} if root.exists() else set()
    ids = {p["id"] for p in registry.get(kind) or []}
    for x in sorted(folders - ids):
        errors.append(f"{kind}/{x} not in registry.yaml")
    for x in sorted(ids - folders):
        errors.append(f"registry entry {x} has no folder {kind}/{x}")
    for name in sorted(folders):
        d = root / name
        for r in required:
            if not (d / r).exists():
                errors.append(f"{kind}/{name} missing {r}")
        meta = None
        if (d / "meta.yaml").exists():
            meta = load(d / "meta.yaml")
            check(meta, meta_schema, f"{kind}/{name}/meta.yaml")
            listed = {p["file"] for p in (meta or {}).get("projects") or []}
            on_disk = {f.name for f in d.glob("project*.yaml")}
            for f in sorted(on_disk - listed):
                errors.append(f"{kind}/{name}/{f} not listed in meta.yaml projects")
            for f in sorted(listed - on_disk):
                errors.append(f"{kind}/{name}: meta.yaml lists missing {f}")
        if (d / "bundle_pointer.yaml").exists():
            bp = load(d / "bundle_pointer.yaml")
            check(bp, "bundle_pointer.schema.yaml", f"{kind}/{name}/bundle_pointer.yaml")
            # the same minimum MSNoise version in meta.yaml and bundle_pointer.yaml
            vm, vb = (meta or {}).get("msnoise_version_min"), (bp or {}).get("msnoise_version_min")
            if vm and vb and str(vm) != str(vb):
                errors.append(f"{kind}/{name}: msnoise_version_min {vb} in bundle_pointer.yaml, "
                              f"{vm} in meta.yaml")
        if "--projects" in sys.argv:
            for f in sorted(d.glob("project*.yaml")):
                s = schema("project.schema.yaml")
                s.pop("unevaluatedProperties", None)
                try:
                    jsonschema.validate(load(f), s)
                    print(f"  OK  {f.relative_to(ROOT)}")
                except jsonschema.ValidationError as e:
                    errors.append(f"{f.relative_to(ROOT)}: {list(e.path)} {e.message[:120]}")

# No data in the repository (bundles go to Zenodo or a server: CONTRIBUTING.md)
DATA_EXT = {".zst", ".tar", ".zip", ".gz", ".nc", ".h5", ".hdf5", ".mseed",
            ".miniseed", ".sac", ".npz", ".npy"}
for kind in KINDS:
    for f in sorted((ROOT / kind).rglob("*")) if (ROOT / kind).exists() else []:
        if not f.is_file():
            continue
        rel = f.relative_to(ROOT)
        limit = 5e6 if f.name == "report.pdf" else 1e6
        if f.suffix.lower() in DATA_EXT or ".D." in f.name:
            errors.append(f"{rel}: data file in the repository (host it, see CONTRIBUTING.md)")
        elif f.stat().st_size > limit:
            errors.append(f"{rel}: {f.stat().st_size / 1e6:.1f} MB, above {limit / 1e6:.0f} MB")

# README figures (kept in git history forever): small and few
IMG_EXT = {".png", ".jpg", ".jpeg", ".webp", ".gif", ".svg"}
for kind in KINDS:
    for d in sorted((ROOT / kind).glob("*/figures")) if (ROOT / kind).exists() else []:
        imgs = [f for f in d.iterdir() if f.suffix.lower() in IMG_EXT]
        if len(imgs) > 5:
            errors.append(f"{d.relative_to(ROOT)}: {len(imgs)} images, at most 5")
        for f in imgs:
            if f.stat().st_size > 300e3:
                errors.append(f"{f.relative_to(ROOT)}: {f.stat().st_size / 1e3:.0f} kB, "
                              f"above 300 kB (smaller width, fewer colours)")

if errors:
    print("\nERRORS:")
    for e in errors:
        print(f"  {e}")
    sys.exit(1)
print("All checks passed.")
