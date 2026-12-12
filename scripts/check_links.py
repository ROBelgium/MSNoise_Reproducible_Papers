#!/usr/bin/env python3
"""Check the external links of every paper and example (weekly CI):

- DOIs of papers (citation.bib via registry.yaml) and examples (references)
  are registered at doi.org;
- FDSN station endpoints of the project files answer (level=station);
- bundle URLs exist and their size matches size_gb in bundle_pointer.yaml
  (HTTP HEAD, FTP SIZE; nothing is downloaded).

    python scripts/check_links.py
"""
import ftplib
import json
import pathlib
import sys
import urllib.parse
import urllib.request

import yaml

ROOT = pathlib.Path(__file__).parent.parent
UA = {"User-Agent": "MSNoise-MRP-linkcheck"}
problems = []


def get(url, method="GET", timeout=60):
    req = urllib.request.Request(url, method=method, headers=UA)
    return urllib.request.urlopen(req, timeout=timeout)


def check(label, fn):
    try:
        msg = fn()
        print(f"  OK  {label}{': ' + msg if msg else ''}")
    except Exception as e:  # noqa: BLE001 - reported, not raised
        problems.append(f"{label}: {e}")
        print(f"  FAIL {label}: {e}")


def doi(d):
    def f():
        with get(f"https://doi.org/api/handles/{urllib.parse.quote(d)}") as r:
            if json.load(r).get("responseCode") != 1:
                raise ValueError("not registered")
    return f


def station(url):
    def f():
        u = url.replace("level=response", "level=station").replace("level=channel", "level=station")
        with get(u, timeout=120) as r:
            if b"<Station" not in r.read():
                raise ValueError("no station in the answer")
    return f


def bundle(url, size_gb):
    def f():
        p = urllib.parse.urlparse(url)
        if p.scheme == "ftp":
            with ftplib.FTP(p.hostname, timeout=60) as ftp:
                ftp.login()
                ftp.voidcmd("TYPE I")
                size = ftp.size(p.path)
        else:
            with get(url, method="HEAD") as r:
                size = int(r.headers.get("Content-Length", -1))
        if size is None or size < 0:
            return "size unknown"
        gb = size / 1e9
        if size_gb and abs(gb - float(size_gb)) > 0.01 * float(size_gb) + 0.001:
            raise ValueError(f"{gb:.3f} GB, bundle_pointer.yaml says {size_gb}")
        return f"{gb:.3f} GB"
    return f


registry = yaml.safe_load((ROOT / "registry.yaml").read_text(encoding="utf-8"))
for kind in ("papers", "examples"):
    for entry in registry.get(kind) or []:
        folder = ROOT / kind / entry["id"]
        print(f"{kind}/{entry['id']}")
        for d in ([entry["doi"]] if entry.get("doi") else []) + list(entry.get("references") or []):
            check(f"doi {d}", doi(d))
        for p in entry.get("projects") or []:
            proj = yaml.safe_load((folder / p["file"]).read_text(encoding="utf-8"))
            st = proj.get("stations")
            if isinstance(st, dict) and st.get("station_endpoint"):
                check(f"{p['file']} station_endpoint", station(st["station_endpoint"]))
        bp = folder / "bundle_pointer.yaml"
        if bp.exists():
            for level, b in (yaml.safe_load(bp.read_text()).get("levels") or {}).items():
                check(f"bundle {level}", bundle(b["url"], b.get("size_gb")))
                if b.get("doi"):
                    check(f"bundle {level} doi {b['doi']}", doi(b["doi"]))

print(f"\n{len(problems)} problem(s)")
for p in problems:
    print("  " + p)
sys.exit(1 if problems else 0)
