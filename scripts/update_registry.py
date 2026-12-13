#!/usr/bin/env python3
"""Sync registry.yaml from papers/ and examples/ folder contents.

Auto-derived from citation.bib + meta.yaml (projects:) + the project files:
    title, authors, year, doi, journal, volume, pages,
    network, period, components, cc_types, n_filters, data_source

Read from meta.yaml (source of truth for manual fields):
    short_description, journal_abbrev, region,
    msnoise_version_min, levels_available, projects

Examples (examples/<id>/): meta.yaml + the first project file; no citation.bib.

Run manually or via CI:
    python scripts/update_registry.py
"""
import os
import pathlib
import re
import sys

import bibtexparser
import yaml

ROOT = pathlib.Path(__file__).parent.parent
REGISTRY = ROOT / "registry.yaml"

MANUAL_DEFAULTS = {
    "short_description": "",
    "journal_abbrev": "",
    "levels_available": [],
    "msnoise_version_min": "2.0.0",
    "region": "",
    "network": "",
    "data_open": False,
    "uses_msnoise": True,
    "validated": False,
}


def parse_bib(path: pathlib.Path) -> dict:
    bib = bibtexparser.loads(path.read_text(encoding="utf-8"))
    e = bib.entries[0]
    authors = [_normalise_author(a.strip()) for a in e.get("author", "").split(" and ")]
    title = e.get("title", "").replace("{", "").replace("}", "")
    title = title.replace("\u2010", "-").replace("\u2011", "-")
    vol = e.get("volume", "")
    return {
        "title": title,
        "authors": authors,
        "year": int(e.get("year", 0)),
        "doi": e.get("doi", ""),
        "journal": e.get("journal", ""),
        "volume": int(vol) if vol.isdigit() else None,
        "pages": e.get("pages", "").replace("--", "-") or None,
    }


def _normalise_author(author: str) -> str:
    """Shorten 'De Plaen, Raphael S. M.' → 'De Plaen, R.S.M.'"""
    if "," not in author:
        return author
    if "," not in author:
        raise ValueError(f"citation.bib author {author!r}: expected 'Last, Given'")
    last, rest = author.split(",", 1)
    given = rest.strip()
    if re.match(r"^[A-Z]\.(\s?[A-Z]\.)*$", given):
        return f"{last.strip()}, {given}"
    initials = "".join(
        f"{w[0].upper()}." for w in re.split(r"[\s\-]+", given) if w and w[0].isupper()
    )
    return f"{last.strip()}, {initials}"


def parse_project(path: pathlib.Path) -> dict:
    proj = yaml.safe_load(path.read_text(encoding="utf-8"))

    g = proj.get("global_1", {})
    period = [str(g.get("startdate", "")), str(g.get("enddate", ""))]
    n_filters = sum(1 for k in proj if re.match(r"filter_\d+$", k))

    cc = proj.get("cc_1", {})
    comps = set()
    for field in ("components_to_compute", "components_to_compute_single_station"):
        val = cc.get(field, "") or ""
        comps.update(c.strip() for c in val.split(",") if c.strip())

    cc_types = set()
    for field in ("cc_type", "cc_type_single_station_AC", "cc_type_single_station_SC"):
        val = cc.get(field)
        if val in ("CC", "PCC"):
            cc_types.add(val)

    ds = proj.get("data_sources") or [{}]
    data_source = ds[0].get("uri", "") if ds else ""

    return {
        "network": "",
        "period": period,
        "components": sorted(comps),
        "cc_types": sorted(cc_types),
        "n_filters": n_filters,
        "data_source": data_source,
    }


def parse_meta(path: pathlib.Path) -> dict:
    """Read meta.yaml — source of truth for all manual fields."""
    if not path.exists():
        return {}
    return yaml.safe_load(path.read_text(encoding="utf-8")) or {}


def build_entry(paper_dir: pathlib.Path) -> dict:
    pid = paper_dir.name
    bib = parse_bib(paper_dir / "citation.bib")
    meta = parse_meta(paper_dir / "meta.yaml")
    proj = parse_project(_main_project(paper_dir, meta))

    entry = {"id": pid}
    entry.update(bib)
    entry.update(proj)

    # Manual fields: meta.yaml wins, fall back to defaults
    for field, default in MANUAL_DEFAULTS.items():
        entry[field] = meta.get(field, default)

    key_order = [
        "id", "title", "authors", "year", "doi", "journal", "journal_abbrev",
        "volume", "pages", "network", "region", "period", "components", "cc_types",
        "n_filters", "short_description", "msnoise_version_min", "levels_available", "data_open", "uses_msnoise", "validated",
        "data_source", "projects",
    ]
    entry["projects"] = meta.get("projects", [])
    return {k: entry[k] for k in key_order if k in entry}


def _main_project(folder: pathlib.Path, meta: dict) -> pathlib.Path:
    """The paper run if there is one, else the first listed file."""
    files = meta.get("projects") or []
    for p in files:
        if p.get("variant") == "paper":
            return folder / p["file"]
    if files:
        return folder / files[0]["file"]
    return sorted(folder.glob("project*.yaml"))[0]


def build_example(ex_dir: pathlib.Path) -> dict:
    meta = parse_meta(ex_dir / "meta.yaml")
    proj = parse_project(_main_project(ex_dir, meta))
    entry = {"id": ex_dir.name}
    entry.update(proj)
    entry.update({k: v for k, v in meta.items()})
    key_order = [
        "id", "title", "kind", "network", "region", "period", "components",
        "cc_types", "n_filters", "short_description", "msnoise_version_min",
        "data_open", "references", "data_source", "projects",
    ]
    return {k: entry[k] for k in key_order if k in entry}


def update():
    papers_root = ROOT / "papers"
    paper_dirs = sorted(d for d in papers_root.iterdir() if d.is_dir())

    if not paper_dirs:
        print("No paper folders found.", file=sys.stderr)
        sys.exit(1)

    papers = []
    ok = True
    for d in paper_dirs:
        project_files = sorted(d.glob("project*.yaml"))
        if not (d / "citation.bib").exists() or not project_files:
            print(f"SKIP {d.name} — missing citation.bib or project*.yaml")
            ok = False     # a folder left out of the registry is an error
            continue
        if not (d / "meta.yaml").exists():
            print(f"WARN {d.name} — missing meta.yaml, using defaults")
        entry = build_entry(d)
        if not entry.get("year"):
            print(f"FAIL {d.name} — no year in citation.bib")
            ok = False
        if not entry.get("short_description"):
            print(f"WARN {d.name} — short_description is empty in meta.yaml")
            ok = False
        papers.append(entry)
        print(f"  OK  {d.name}")

    papers.sort(key=lambda p: (p["year"], p["id"]))

    examples = []
    ex_root = ROOT / "examples"
    for d in sorted(x for x in ex_root.iterdir() if x.is_dir()) if ex_root.exists() else []:
        if not (d / "meta.yaml").exists() or not list(d.glob("project*.yaml")):
            print(f"SKIP {d.name} — missing meta.yaml or project*.yaml")
            ok = False
            continue
        examples.append(build_example(d))
        print(f"  OK  examples/{d.name}")

    header = (
        "# MSNoise Reproducible Papers - machine-readable registry\n"
        "# Each entry corresponds to a folder under papers/ or examples/\n"
        "# Validated by _schema/registry.schema.yaml on PR\n"
        "# Generated by: python scripts/update_registry.py\n\n"
    )
    body = yaml.dump({"papers": papers, "examples": examples}, allow_unicode=True, sort_keys=False,
                     default_flow_style=False)
    tmp = REGISTRY.with_name(REGISTRY.name + ".tmp")   # never a truncated registry
    tmp.write_text(header + body, encoding="utf-8")
    os.replace(tmp, REGISTRY)
    print(f"registry.yaml updated ({len(papers)} papers, {len(examples)} examples).")
    if not ok:
        print("WARNING: some short_description fields are empty — fill in meta.yaml",
              file=sys.stderr)
        sys.exit(2)


if __name__ == "__main__":
    update()
