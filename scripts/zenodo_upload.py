#!/usr/bin/env python3
"""Upload data bundles of a paper or example to Zenodo, as a DRAFT record.

    python scripts/zenodo_upload.py papers/2016_Taira_Lassen \\
        bundles/level_dvv.tar.zst --level dvv --run recommended \\
        --creator "Lecocq, Thomas; Royal Observatory of Belgium" [--sandbox]

The record gets: title and description from the folder, the paper DOI as
"is supplement to", keywords, license CC-BY-4.0, version (MSNoise version).
Every file is uploaded as ``<id>_<run>_<level>.tar.zst`` (e.g.
``2016_Taira_Lassen_recommended_dvv.tar.zst``, whatever the local name), its MD5
checked against Zenodo's, and the lines for
``bundle_pointer.yaml`` are printed (SHA-256, size, URL).

Nothing is published: open the printed draft link, check, press Publish.
The file URLs work once the record is published.

Authentication: ``ZENODO_TOKEN`` (or ``ZENODO_SANDBOX_TOKEN`` with
--sandbox) if set; otherwise no token is sent, for environments where a proxy
adds it (Claude Code network secret).
"""
import argparse
import hashlib
import json
import os
import pathlib
import sys
import urllib.parse
import urllib.request

import yaml

ROOT = pathlib.Path(__file__).parent.parent


def api(base, method, path, data=None, raw=None, token=None, ctype="application/json",
        size=None):
    """*raw*: bytes or an open file (streamed, *size* bytes)."""
    url = path if path.startswith("http") else f"{base}/api{path}"
    # the token only goes to Zenodo over https (bucket links come from the API)
    u = urllib.parse.urlsplit(url)
    if u.scheme != "https" or u.hostname not in (urllib.parse.urlsplit(base).hostname,):
        sys.exit(f"refusing to send the token to {url}")
    body = raw if raw is not None else (json.dumps(data).encode() if data is not None else None)
    req = urllib.request.Request(url, data=body, method=method)
    if body is not None:
        req.add_header("Content-Type", ctype)
    if size is not None:
        req.add_header("Content-Length", str(size))
    if token:
        req.add_header("Authorization", f"Bearer {token}")
    with urllib.request.urlopen(req, timeout=3600) as r:
        txt = r.read()
    return json.loads(txt) if txt else {}


def digest(path, algo):
    h = hashlib.new(algo)
    with open(path, "rb") as fh:
        for chunk in iter(lambda: fh.read(1 << 20), b""):
            h.update(chunk)
    return h.hexdigest()


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("folder", help="papers/<id> or examples/<id>")
    ap.add_argument("files", nargs="+", help="bundle archives (.tar.zst)")
    ap.add_argument("--level", action="append", required=True,
                    choices=["preprocess", "cc", "stack", "mwcs", "stretching", "wavelet", "dvv"],
                    help="level of each file, in the same order (dvv, stack, ...)")
    ap.add_argument("--run", default="recommended", choices=["paper", "recommended"])
    ap.add_argument("--creator", action="append", required=True,
                    help='"Family, Given; Affiliation" (repeat for several)')
    ap.add_argument("--msnoise-version", default="2.0.0")
    ap.add_argument("--community", default=None)
    ap.add_argument("--sandbox", action="store_true")
    a = ap.parse_args()
    if len(a.level) != len(a.files):
        sys.exit("one --level per file")

    base = "https://sandbox.zenodo.org" if a.sandbox else "https://zenodo.org"
    token = os.environ.get("ZENODO_SANDBOX_TOKEN" if a.sandbox else "ZENODO_TOKEN")
    folder = (ROOT / a.folder).resolve()
    meta = yaml.safe_load((folder / "meta.yaml").read_text())
    registry = yaml.safe_load((ROOT / "registry.yaml").read_text())
    entry = next(e for k in ("papers", "examples") for e in registry.get(k) or []
                 if e["id"] == folder.name)
    run = next(p for p in meta["projects"] if p["variant"] == a.run)
    title = entry.get("title", folder.name)
    creators = []
    for c in a.creator:
        name, _, aff = c.partition(";")
        creators.append({"name": name.strip(), **({"affiliation": aff.strip()} if aff.strip() else {})})
    description = (
        f"<p>MSNoise {a.msnoise_version} results ({', '.join(a.level)} level) of the "
        f"{a.run} run of <b>{title}</b>, from the MSNoise Reproducible Papers registry "
        f"(<a href='https://robelgium.github.io/MSNoise_Reproducible_Papers/'>site</a>, "
        f"folder <code>{folder.parent.name}/{folder.name}</code>, project file "
        f"<code>{run['file']}</code>).</p>"
        f"<p>Run: {run.get('validated_with', '')}. Result: {run.get('result', '')}</p>"
        "<p>Each file is an MSNoise project archive (.tar.zst); read it with "
        "<code>msnoise.papers.MRP().get_paper(...).get_project(level)</code> or "
        "<code>msnoise project import</code>.</p>")
    md = {
        "upload_type": "dataset",
        "title": f"MSNoise {a.run} run: {title} — {', '.join(a.level)}",
        "creators": creators,
        "description": description,
        "license": "cc-by-4.0",
        "access_right": "open",
        "keywords": ["MSNoise", "ambient seismic noise", "dv/v", "seismic interferometry",
                     entry.get("region", ""), entry.get("network", "")],
        "version": a.msnoise_version,
        "prereserve_doi": True,
    }
    if entry.get("doi"):
        md["related_identifiers"] = [{"identifier": entry["doi"], "relation": "isSupplementTo",
                                      "scheme": "doi"}]
    if a.community:
        md["communities"] = [{"identifier": a.community}]

    dep = api(base, "POST", "/deposit/depositions", {"metadata": md}, token=token)
    bucket = dep["links"]["bucket"]
    doi = dep["metadata"].get("prereserve_doi", {}).get("doi", "")
    print(f"Draft: {base}/deposit/{dep['id']}   reserved DOI: {doi}")
    print("bundle_pointer.yaml (valid once published):")
    for path, level in zip(a.files, a.level):
        p = pathlib.Path(path)
        name = f"{folder.name}_{a.run}_{level}.tar.zst"   # self-describing once downloaded
        with open(p, "rb") as fh:   # streamed: bundles reach tens of GB
            up = api(base, "PUT", f"{bucket}/{name}", raw=fh, token=token,
                     ctype="application/octet-stream", size=p.stat().st_size)
        md5 = digest(p, "md5")
        if up.get("checksum", "").replace("md5:", "") != md5:
            sys.exit(f"{name}: checksum mismatch after upload ({up.get('checksum')} vs md5:{md5})")
        print(f"  {level}:")
        print(f"    description: '{a.run} run ({run['file']}): {level} level'")
        print(f"    url: {base}/records/{dep['id']}/files/{name}")
        print(f"    sha256: {digest(p, 'sha256')}")
        print(f"    size_gb: {round(p.stat().st_size / 1e9, 4)}")


if __name__ == "__main__":
    main()
