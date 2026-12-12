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
        jsonschema.validate(data, schema(schema_name))
        print(f"  OK  {label}")
    except jsonschema.ValidationError as e:
        errors.append(f"{label}: {list(e.path)} {e.message[:160]}")
        print(f"  FAIL {label}: {list(e.path)} {e.message[:160]}")


registry = load(ROOT / "registry.yaml")
check(registry, "registry.schema.yaml", "registry.yaml")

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
            check(load(d / "bundle_pointer.yaml"), "bundle_pointer.schema.yaml",
                  f"{kind}/{name}/bundle_pointer.yaml")
        if "--projects" in sys.argv:
            for f in sorted(d.glob("project*.yaml")):
                s = schema("project.schema.yaml")
                s.pop("unevaluatedProperties", None)
                try:
                    jsonschema.validate(load(f), s)
                    print(f"  OK  {f.relative_to(ROOT)}")
                except jsonschema.ValidationError as e:
                    errors.append(f"{f.relative_to(ROOT)}: {list(e.path)} {e.message[:120]}")

if errors:
    print("\nERRORS:")
    for e in errors:
        print(f"  {e}")
    sys.exit(1)
print("All checks passed.")
