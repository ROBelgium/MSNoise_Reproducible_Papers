# Repository Structure & Development Notes

*Last updated: April 2026*

---

## Overview

`MSNoise_Reproducible_Papers` is a lightweight registry of published studies that used (or can be reproduced with) [MSNoise](https://github.com/ROBelgium/MSNoise). Each paper folder contains everything needed to re-initialise an MSNoise 2.x project from scratch and, where data bundles are published, to run the full analysis pipeline.

---

## Repository layout

```
MSNoise_Reproducible_Papers/
├── README.md                          ← auto-generated papers table
├── registry.yaml                      ← machine-readable index (auto-generated)
├── LICENCE.TXT
├── _schema/
│   ├── registry.schema.yaml           ← JSON-schema for registry.yaml
│   ├── meta.schema.yaml               ← JSON-schema for each paper meta.yaml
│   ├── example_meta.schema.yaml       ← JSON-schema for each example meta.yaml
│   ├── projects.schema.yaml           ← the projects: list (shared)
│   └── bundle_pointer.schema.yaml     ← JSON-schema for bundle_pointer.yaml
├── scripts/
│   ├── update_registry.py             ← regenerates registry.yaml from papers/ and examples/
│   ├── update_readme.py               ← regenerates the papers and examples tables in README.md
│   ├── validate_repo.py               ← schemas + folder layout (CI)
│   └── check_projects.py             ← runs msnoise db init on every project*.yaml
├── papers/
│   └── <YYYY_FirstAuthor_ShortTitle>/
│       ├── project_paper.yaml         ← the paper's config 1:1 (importable)
│       ├── project_recommended.yaml   ← (optional) same data, current best practice
│       ├── citation.bib               ← BibTeX reference
│       ├── meta.yaml                  ← display/editorial fields
│       ├── README.md                  ← paper summary & processing notes
│       └── bundle_pointer.yaml        ← (optional) URLs to archived data bundles
├── examples/
│   └── <id>/                          ← case studies, small tests, tutorial data
│       ├── project_recommended.yaml
│       ├── meta.yaml                  ← _schema/example_meta.schema.yaml
│       └── README.md
└── .github/workflows/
    ├── validate.yml                   ← schema + registry consistency CI
    └── validate_projects.yml          ← MSNoise db init end-to-end CI
```

### Files per paper

| File | Auto-derived from | Purpose |
|------|------------------|---------|
| `project_paper.yaml` | manual | The paper's MSNoise config 1:1; values frozen, only parameter renames when MSNoise renames a parameter |
| `project_recommended.yaml` | manual | (optional) Same data, stations, period, bands; current MSNoise best practice; may change, re-validate |
| `citation.bib` | manual | BibTeX entry |
| `meta.yaml` | manual | Display fields: `journal_abbrev`, `region`, `network`, `short_description`, `msnoise_version_min`, `levels_available`, `data_open`, `uses_msnoise`, `validated`, `projects` (one entry per project file: `file`, `variant` paper/recommended, `site`, optional `validated_with`, `result`) |
| `README.md` | manual | Paper summary, network/period, processing notes, data access |
| `figures/` | the notebook or a script next to them | (optional) Up to 5 images shown in the README (station map, key results), ≤ 300 kB each (git keeps every version). Our own runs, never copies of the paper's figures; caption with MSNoise version and run date |
| `registry.yaml` | `update_registry.py` | Machine-readable index aggregated from `citation.bib` + project files + `meta.yaml` (papers) and `meta.yaml` + project files (examples) |
| `README.md` (root) | `update_readme.py` | Papers table with emoji flags |

Papers with two independent datasets use one file per site: `project_paper_<site>.yaml` (e.g. `project_paper_pdf.yaml`, `project_paper_ruapehu.yaml`).

---

## Current papers and examples

See the tables in [README.md](README.md) (generated from `registry.yaml`) or the
[documentation site](https://robelgium.github.io/MSNoise_Reproducible_Papers/).

---

## CI checks

### `validate.yml` (lightweight, runs on every push/PR)

- `registry.yaml` and the README tables are up to date (`update_registry.py`, `update_readme.py`, then a diff)
- `scripts/validate_repo.py`: schemas of `registry.yaml`, every `meta.yaml` (papers and examples) and `bundle_pointer.yaml`; every folder listed in the registry and the reverse; required files present; every `project*.yaml` listed in its `meta.yaml` `projects:`
- `scripts/validate_repo.py --projects`: every project file against the schema generated from MSNoise master

### `validate_projects.yml` (heavier, runs when `project*.yaml` files change)

Installs MSNoise from `master` once, then calls `scripts/check_projects.py` which loops over all `papers/**/project*.yaml` and `examples/**/project*.yaml` and runs:

```
msnoise db init --tech 1 --from-yaml <path>
```

in a fresh temporary directory for each file. All failures are collected before exiting so the full picture is visible in one run. Can also be run locally:

```bash
pip install "git+https://github.com/ROBelgium/MSNoise.git@master"

# test all papers
python scripts/check_projects.py

# test a single paper
python scripts/check_projects.py papers/2024_Yates_RuapehuSnow/project_paper.yaml
```

### `weekly.yml` (Mondays, or by hand from the Actions tab)

- every project file imports with MSNoise master (catches parameter renames);
- `scripts/check_links.py`: DOIs registered, FDSN station endpoints answer, bundle URLs exist with the size in `bundle_pointer.yaml`;
- `scripts/run_example.py`: every example of kind `test` runs end to end and its network dv/v matches `expected_dvv.csv` (0.01 %); `--update` rewrites the reference after an intended change.

A failure opens (or comments on) the issue labelled `weekly-check`.

### `docs.yml`

Builds the Sphinx site on every PR (warnings are errors); on `main`, publishes it to GitHub Pages (`gh-pages` branch).

---

## Adding a paper

1. Create `papers/<YYYY_Author_Title>/` with:
   - `project_paper.yaml` — copy closest existing paper as template (optional: `project_recommended.yaml`)
   - `citation.bib` — BibTeX entry
   - `meta.yaml` — copy template below, fill in all fields
   - `README.md` — summary, network/period, processing notes, data access

2. Run both scripts and commit the results:

```bash
python scripts/update_registry.py   # regenerates registry.yaml
python scripts/update_readme.py     # regenerates papers table in README.md
git add .
git commit -m "Add <YYYY_Author_Title>"
```

3. Open a PR — CI will validate schemas, registry consistency, and attempt `db init` for every project file.

### `meta.yaml` template

```yaml
journal_abbrev: ""          # e.g. GRL, SRL, JGR Solid Earth
region: ""                  # geographic region / volcano name
network: ""                 # FDSN network code(s)
short_description: ""       # one-line approach summary for the table
msnoise_version_min: "2.0.0"
levels_available: []        # populated when bundles are published
data_open: false            # true if data is freely available (FDSN or archive)
uses_msnoise: true          # false for reproductions of pre-MSNoise studies
validated: false            # set to true once pipeline runs end-to-end
projects:                   # one entry per project file
  - file: project_paper.yaml
    variant: paper          # paper | recommended
    site: null              # dataset name if the paper has several
    # validated_with: "2.0.0 (commit), YYYY-MM-DD"
    # result: "dv/v ... (paper: ...)"
```

### `data_sources` requirement in project files

Every `data_sources` entry must have a `name` field distinct from `"local"` (which is reserved by MSNoise as the default local SDS source):

```yaml
data_sources:
  - name: geonet-fdsn          # required; must be unique, not "local"
    uri: "fdsn://https://service.geonet.org.nz"
    network: "NZ"
    channels: "HH?"
```

---

## Data bundles

Pre-computed results (MSNoise project archives, `.tar.zst`, one per entry level)
let users start from a level instead of recomputing. Rules:

- **Never commit a bundle (or any data file) to this repository.** Git keeps
  every committed file in its history for good, and every clone downloads it.
  CI rejects `.tar.zst`, `.tar`, `.zip`, `.nc`, `.h5`, MiniSEED/SAC files and any
  file above 1 MB (`report.pdf` up to 5 MB).
- **Host bundles outside the repository.** Preferred: Zenodo (a DOI per bundle
  and version, citable, long-term); an institutional HTTPS or FTP server is
  accepted. Link the paper DOI in the Zenodo record ("is supplement to").
- **Create them with MSNoise:** `msnoise project export --level dvv
  --level stack --output-dir bundles/` (outside this repository) writes the
  archives and their SHA-256.
- **Describe them in `bundle_pointer.yaml`:** for each level, `description`
  (which run: `project_paper.yaml` or `project_recommended.yaml`, which methods
  and stacks), `url`, `sha256`, `size_gb`. `msnoise_version_min` is a plain
  release number (`2.0.0`), not a development version.
- **Upload to Zenodo:** `python scripts/zenodo_upload.py papers/<id> <archive>... --level <level>... --run recommended --creator "Family, Given; Affiliation"` creates a draft record (paper DOI as "is supplement to", CC-BY-4.0, keywords), uploads the files as `<id>_<run>_<level>.tar.zst` and checks them, and prints the `bundle_pointer.yaml` lines. Publish the draft on Zenodo yourself. Token: `ZENODO_TOKEN` (scopes `deposit:write`, `deposit:actions`); `--sandbox` uses sandbox.zenodo.org and `ZENODO_SANDBOX_TOKEN`.
- **License:** derived products of open data, e.g. CC-BY-4.0; check the
  license of the data centre.
- The weekly CI checks that every bundle URL answers with the size given in
  `bundle_pointer.yaml`.

---

## `validated` flag

The `validated: false` flag in `meta.yaml` tracks whether a project has been run end-to-end (data download → full pipeline → final dv/v plots). The CI only tests `db init` (structural validity). Once a paper is fully validated:

1. Set `validated: true` in `meta.yaml`
2. Run `python scripts/update_registry.py && python scripts/update_readme.py`
3. The ✅ column in the README table updates automatically

---

## Known config key names (MSNoise 2.x)

A few non-obvious mappings that differ from MSNoise 1.x or from paper notation:

| Category | Correct key | Wrong (ignored) |
|----------|-------------|-----------------|
| `mwcs` | `freqmin`, `freqmax` | `mwcs_low`, `mwcs_high` |
| `mwcs_dtt` | `dtt_maxdtt` | `dtt_maxdt` |
| `wavelet_dtt` | `wct_dtt_freqmin`, `wct_dtt_freqmax` | `wct_freqmin`, `wct_freqmax` |
| `data_sources` | requires `name:` field | without `name`, `db init` stops with an error |
