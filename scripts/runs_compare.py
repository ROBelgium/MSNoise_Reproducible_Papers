"""Paper and recommended runs of a registry entry: workflow graphs (SVG, in the
style of the MSNoise web admin), the parameters that differ, and the result of
each run. Used by gen_notebook_rst.py; no MSNoise database needed (the graph is
read from the ``after:`` links of the project files).

    python scripts/runs_compare.py papers/2016_Taira_Lassen   # prints the RST
"""
import csv
import html
import pathlib
import re
import sys

import yaml

STEP = re.compile(r"^([a-z_]+)_(\d+)$")
ORDER = ["global", "preprocess", "psd", "psd_rms", "cc", "filter", "stack", "refstack",
         "mwcs", "mwcs_dtt", "mwcs_dtt_dvv", "stretching", "stretching_dvv",
         "wavelet", "wavelet_dtt", "wavelet_dtt_dvv"]
TITLE = {"global": "Global", "preprocess": "Preprocess", "psd": "PSD", "psd_rms": "PSD RMS",
         "cc": "Cross-correlation", "filter": "Filter", "stack": "Moving stacks",
         "refstack": "Reference", "mwcs": "MWCS", "mwcs_dtt": "MWCS dt/t",
         "mwcs_dtt_dvv": "MWCS dv/v", "stretching": "Stretching",
         "stretching_dvv": "Stretching dv/v", "wavelet": "WCT", "wavelet_dtt": "WCT dt/t",
         "wavelet_dtt_dvv": "WCT dv/v"}
DVV = ("mwcs", "stretching", "wavelet")
SKIP_KEYS = {"after"}


def load(path):
    doc = yaml.safe_load(pathlib.Path(path).read_text(encoding="utf-8")) or {}
    return {k: (v or {}) for k, v in doc.items() if STEP.match(k)}


def _after(v):
    a = v.get("after") or []
    return [a] if isinstance(a, str) else list(a)


def _bands(steps):
    """Band label of each step: its filter's freqmin–freqmax, inherited downstream."""
    band = {}
    for name in sorted(steps, key=lambda n: ORDER.index(STEP.match(n)[1]) if STEP.match(n)[1] in ORDER else 99):
        cat = STEP.match(name)[1]
        v = steps[name]
        if cat == "filter" and "freqmin" in v:
            band[name] = f"{v.get('freqmin')}–{v.get('freqmax')} Hz"
        else:
            parents = {band.get(p) for p in _after(v) if band.get(p)}
            if len(parents) == 1:  # a step fed by several bands gets no label
                band[name] = parents.pop()
    return band


def svg(steps, mark=None, title=""):
    """Layered SVG of the workflow (column = depth, one lane per band).
    *mark*: {step: "changed" | "added"} drawn in colour."""
    mark = mark or {}
    depth = {}

    def d(n, seen=()):
        if n in depth:
            return depth[n]
        ps = [p for p in _after(steps[n]) if p in steps and p not in seen]
        depth[n] = 0 if not ps else 1 + max(d(p, seen + (n,)) for p in ps)
        return depth[n]
    for n in steps:
        d(n)
    band = _bands(steps)
    fset = {band[n]: int(STEP.match(n)[2]) for n in steps if STEP.match(n)[1] == "filter" and n in band}

    def lane(n):
        cat = STEP.match(n)[1]
        if cat in ("psd", "psd_rms"):
            return (2, 0)
        return (1, fset.get(band.get(n), 0)) if band.get(n) else (0, 0)
    cols = {}
    for n in sorted(steps, key=lambda n: (lane(n), ORDER.index(STEP.match(n)[1]) if STEP.match(n)[1] in ORDER else 99,
                                          int(STEP.match(n)[2]))):
        cols.setdefault(depth[n], []).append(n)
    W, H, dx, dy = 150, 50, 172, 60
    pos = {}
    for c, col in cols.items():
        for r, n in enumerate(col):
            pos[n] = (10 + c * dx, 28 + r * dy)
    width = 20 + (max(cols) + 1) * dx if cols else 300
    height = 38 + max(len(c) for c in cols.values()) * dy if cols else 100
    out = [f'<svg class="mrp-wf" viewBox="0 0 {width} {height}" '
           f'style="width:100%;height:auto;max-width:{width}px" role="img" aria-label="workflow {html.escape(title)}">',
           '<defs><marker id="arr" viewBox="0 0 10 10" refX="9" refY="5" markerWidth="7" '
           'markerHeight="7" orient="auto-start-reverse"><path d="M0,0 L10,5 L0,10 z" '
           'fill="#9aa3ad"/></marker></defs>',
           f'<text x="10" y="18" class="t">{html.escape(title)}</text>']
    for n in steps:
        for p in _after(steps[n]):
            if p in pos and n in pos:
                (x1, y1), (x2, y2) = pos[p], pos[n]
                x1, y1, y2 = x1 + W, y1 + H / 2, y2 + H / 2
                mx = (x1 + x2) / 2
                dash = ' stroke-dasharray="3 3"' if STEP.match(p)[1] == "stack" and STEP.match(n)[1] == "refstack" else ""
                out.append(f'<path d="M{x1},{y1} C{mx},{y1} {mx},{y2} {x2 - 2},{y2}" '
                           f'fill="none" stroke="#9aa3ad" stroke-width="1.3"{dash} marker-end="url(#arr)"/>')
    for n, (x, y) in pos.items():
        cat = STEP.match(n)[1]
        stroke = {"changed": "#d97706", "added": "#16a34a"}.get(mark.get(n),
                                                                "#2563eb" if cat.split("_")[0] in DVV else "#c4cbd3")
        sw = 2.6 if n in mark else 1.4
        out.append(f'<g><title>{html.escape(n)}{" (" + mark[n] + ")" if n in mark else ""}</title>'
                   f'<rect x="{x}" y="{y}" width="{W}" height="{H}" rx="7" fill="#fff" '
                   f'stroke="{stroke}" stroke-width="{sw}"/>'
                   f'<text x="{x + 9}" y="{y + 17}" class="n">{html.escape(TITLE.get(cat, cat))}</text>'
                   f'<text x="{x + 9}" y="{y + 31}" class="m">{html.escape(n)}</text>'
                   + (f'<text x="{x + 9}" y="{y + 44}" class="b">{html.escape(band[n])}</text>' if n in band else "")
                   + '</g>')
    out.append("</svg>")
    return "".join(out)


def defaults():
    """MSNoise default value of every parameter, from its config CSVs: the folder
    in $MSNOISE_CONFIG_DIR (the docs CI checks it out), else the installed
    package, else none."""
    import os
    if os.environ.get("MSNOISE_CONFIG_DIR"):
        root = pathlib.Path(os.environ["MSNOISE_CONFIG_DIR"])
    else:
        try:
            import importlib.resources as ir
            root = ir.files("msnoise") / "config"
            root.iterdir()
        except Exception:  # noqa: BLE001 - MSNoise not installed: no defaults
            return {}
    out = {}
    for f in root.iterdir():
        m = re.match(r"config_(.+)\.csv$", f.name)
        if not m:
            continue
        with f.open(encoding="utf-8") as fh:
            for row in csv.reader(fh):
                if row and row[0] != "name" and len(row) > 1:
                    out[(m[1], row[0])] = row[1]
    return out


def diff(paper, rec):
    """Rows (step, parameter, paper value, recommended value) where they differ.
    An unset value shows as MSNoise's default."""
    dflt = defaults()
    rows = []
    for n in sorted(set(paper) | set(rec), key=lambda n: (ORDER.index(STEP.match(n)[1]) if STEP.match(n)[1] in ORDER else 99, n)):
        cat = STEP.match(n)[1]
        a, b = paper.get(n), rec.get(n)
        if a is None or b is None:
            rows.append((n, "(step)", "—" if a is None else "yes", "—" if b is None else "yes"))
            continue
        for k in sorted((set(a) | set(b)) - SKIP_KEYS):
            va = a.get(k, None)
            vb = b.get(k, None)
            if str(va) == str(vb):
                continue
            d = dflt.get((cat, k))
            fa = str(va) if va is not None else (f"{d} (default)" if d is not None else "(default)")
            fb = str(vb) if vb is not None else (f"{d} (default)" if d is not None else "(default)")
            if fa.replace(" (default)", "") == fb.replace(" (default)", ""):
                continue
            rows.append((n, k, fa, fb))
    return rows


STYLE = (".mrp-wf text{font-family:system-ui,sans-serif}.mrp-wf .t{font-size:13px;font-weight:600}"
         ".mrp-wf .n{font-size:12px;fill:#1f2937}.mrp-wf .m{font-size:10px;fill:#6b7280;"
         "font-family:monospace}.mrp-wf .b{font-size:10px;fill:#2563eb}"
         ".mrp-runs{display:flex;flex-wrap:wrap;gap:16px}"
         ".mrp-runs>div{flex:1 1 520px;min-width:0}")


def rst(folder):
    """RST section for one paper or example folder ('' if no runs listed)."""
    folder = pathlib.Path(folder)
    meta = yaml.safe_load((folder / "meta.yaml").read_text(encoding="utf-8")) or {}
    runs = meta.get("projects") or []
    if not runs:
        return ""
    lines = ["Runs", "----", "",
             "``project_paper*.yaml`` reproduces the paper's processing; "
             "``project_recommended*.yaml`` runs the same data with current MSNoise "
             "best practice. Import either with ``msnoise db init --from-yaml``.", ""]
    lines += [".. list-table::", "   :header-rows: 1", "   :widths: 22 12 22 44", "",
              "   * - File", "     - Run", "     - Validated with", "     - Result"]
    def cell(text):   # one line of plain text: no RST directive from meta.yaml
        t = " ".join(str(text).split())
        return "\\" + t if t.startswith("..") else t
    for r in runs:
        lines += [f"   * - ``{cell(r['file'])}``",
                  f"     - {cell(r['variant'])}" + (f" ({cell(r['site'])})" if r.get("site") else ""),
                  f"     - {cell(r.get('validated_with', '—'))}", f"     - {cell(r.get('result', '—'))}"]
    lines.append("")
    sites = sorted({r.get("site") for r in runs}, key=lambda s: s or "")
    for site in sites:
        by = {r["variant"]: folder / r["file"] for r in runs if r.get("site") == site}
        if "paper" not in by or "recommended" not in by:
            continue
        paper, rec = load(by["paper"]), load(by["recommended"])
        rows = diff(paper, rec)
        mark = {}
        for n, k, a, b in rows:
            mark[n] = "added" if k == "(step)" and a == "—" else ("changed" if n not in mark else mark[n])
        head = "Paper and recommended" + (f" — {site}" if site else "")
        lines += [head, "~" * len(head), "",
                  "Workflows side by side. In the recommended run, steps with other "
                  "parameters are outlined in orange, steps it adds in green; dv/v "
                  "methods in blue.", "",
                  ".. raw:: html", "",
                  f"   <style>{STYLE}</style>",
                  '   <div class="mrp-runs"><div>' + svg(paper, title="paper") + "</div><div>"
                  + svg(rec, mark=mark, title="recommended") + "</div></div>", ""]
        if rows:
            lines += ["Parameters that differ (an unset value is MSNoise's default):", "",
                      ".. list-table::", "   :header-rows: 1", "   :widths: 18 28 27 27", "",
                      "   * - Step", "     - Parameter", "     - Paper", "     - Recommended"]
            for n, k, a, b in rows:
                if k != "(step)":
                    lines += [f"   * - ``{n}``", f"     - ``{k}``", f"     - {a}", f"     - {b}"]
            lines.append("")
            for run, idx in (("paper", 3), ("recommended", 2)):  # absent from the other run
                only = [r[0] for r in rows if r[1] == "(step)" and r[idx] == "—"]
                if only:
                    lines += [f"Steps only in the {run} run: "
                              + ", ".join(f"``{n}``" for n in only) + ".", ""]
    return "\n".join(lines) + "\n"


if __name__ == "__main__":
    print(rst(sys.argv[1]))
