#!/usr/bin/env python3
"""Regenerate the Papers and Examples tables in README.md from registry.yaml.

Run manually or via CI:
    python scripts/update_readme.py
"""
import pathlib
import yaml

ROOT = pathlib.Path(__file__).parent.parent
REGISTRY = ROOT / "registry.yaml"
README = ROOT / "README.md"
START = "<!-- PAPERS_START -->"
END = "<!-- PAPERS_END -->"
EX_START = "<!-- EXAMPLES_START -->"
EX_END = "<!-- EXAMPLES_END -->"


def fmt_authors(authors: list) -> str:
    def last(a):
        return a.split(",")[0].strip()
    if len(authors) == 1:
        return last(authors[0])
    if len(authors) == 2:
        return f"{last(authors[0])} & {last(authors[1])}"
    return f"{last(authors[0])} et al."


def build_table(papers: list) -> str:
    rows = [
        "| Year | Reference | Network | Approach | Data | MSNoise | E2E ✔ | Runs | Project |",
        "|------|-----------|---------|----------|------|---------|-------|------|---------|",
    ]
    for p in sorted(papers, key=lambda x: x["year"]):
        authors = fmt_authors(p["authors"])
        journal = p.get("journal_abbrev") or p["journal"]
        ref = f"[{_md(authors)}, *{_md(journal)}*](https://doi.org/{_md(p['doi']).replace(' ', '')})"
        network = _md(f"{p['network']} - {p.get('region', '')}")
        approach = _md(p.get("short_description", ""))
        data_flag = "✅" if p.get("data_open") else "❌"
        msnoise_flag = "✅" if p.get("uses_msnoise") else "❌"
        validated_flag = "✅" if p.get("validated") else "❌"
        project_link = f"[🔗](papers/{p['id']})"
        runs = _runs(p)
        rows.append(f"| {p['year']} | {ref} | {network} | {approach} | {data_flag} | {msnoise_flag} | {validated_flag} | {runs} | {project_link} |")
    return "\n".join(rows)


def _md(text) -> str:
    """A registry string as one Markdown table cell: no newline, no pipe, no
    raw HTML (the README is rendered on GitHub)."""
    return (str(text).replace("\n", " ").replace("|", "\\|")
            .replace("<", "&lt;").replace(">", "&gt;"))


def _runs(entry: dict) -> str:
    """paper / recommended, once each (sites are in the folder)."""
    seen = []
    for p in entry.get("projects") or []:
        if p["variant"] not in seen:
            seen.append(p["variant"])
    return ", ".join(seen)


def build_examples_table(examples: list) -> str:
    if not examples:
        return "*None yet.*"
    rows = [
        "| Example | Kind | Network | Description | Data | Runs |",
        "|---------|------|---------|-------------|------|------|",
    ]
    for e in examples:
        network = _md(f"{e['network']} - {e.get('region', '')}")
        data_flag = "✅" if e.get("data_open") else "❌"
        rows.append(f"| [{_md(e['title'])}](examples/{e['id']}) | {e['kind'].replace('_', ' ')} "
                    f"| {network} | {_md(e.get('short_description', ''))} | {data_flag} | {_runs(e)} |")
    return "\n".join(rows)


def _replace(text: str, start: str, end: str, table: str) -> str:
    if start not in text or end not in text:
        raise ValueError(f"Markers {start!r} / {end!r} not found in README.md")
    return text[:text.index(start) + len(start)] + "\n" + table + "\n" + text[text.index(end):]


def update():
    registry = yaml.safe_load(REGISTRY.read_text(encoding="utf-8"))
    readme = README.read_text(encoding="utf-8")
    readme = _replace(readme, START, END, build_table(registry["papers"]))
    readme = _replace(readme, EX_START, EX_END,
                      build_examples_table(registry.get("examples") or []))
    README.write_text(readme, encoding="utf-8")
    print("README.md updated.")


if __name__ == "__main__":
    update()
