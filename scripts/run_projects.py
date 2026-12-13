#!/usr/bin/env python3
"""Run the project files of the registry with the installed MSNoise.

One MSNoise project per project file, in ``WORKDIR/<id>/<variant>[_<site>]/``:
create it (SQLite, or one database per project on a MySQL / PostgreSQL server
such as MSNoiseDB), get the data, run the whole workflow, write a summary, and
optionally export the data levels as bundles. A second call resumes what is
not finished, or reruns from a step after an MSNoise change.

Examples::

    # everything, SQLite, data streamed from FDSN
    python scripts/run_projects.py /data/mrp

    # one paper, PostgreSQL (MSNoiseDB), 8 workers, raw data kept for next time
    export MRP_DB_PASSWORD=...
    python scripts/run_projects.py /data/mrp --only 2016_Taira_Lassen \\
        --db postgresql://msnoise@localhost:5099 -t 8 --raw-cache /data/raw

    # after an MSNoise change: keep the preprocessed days, redo CC and after
    python scripts/run_projects.py /data/mrp --rerun-from cc

    # bundles for the FTP / Zenodo
    python scripts/run_projects.py /data/mrp --export /data/bundles --levels dvv stack

What is kept between runs (by default the project folders are kept):

- ``--raw-cache DIR``: raw waveforms downloaded once (``msnoise utils
  download``) into ``DIR/<id>/SDS``, shared by the runs of a paper; projects
  then read them as a local archive. ``DIR/<id>/downloads.json`` records each
  download (dates, stations, components): a run it covers downloads nothing. Without it, days are streamed from FDSN and not stored.
- ``--keep-preprocessed``: preprocessed days stored in the project
  (``preprocess.preprocess_store = Y``) so that ``--rerun-from cc`` skips the
  download and the preprocessing. Another run of the same paper with the same
  preprocessing (section, dates, data sources, stations) then uses these days
  (a link to the first run's folder) instead of preprocessing them again.
- ``--fresh``: delete the project folders first, and their databases on a
  server (not the raw cache). Without it, a server database left from an
  earlier run whose folder is gone stops that project with a message.

Fail-safe, project after project:

- an error in one project (bad file, data source down, crash) is recorded in
  the summary and the next project starts;
- the summary is written after every project; a project already ``ok`` is
  skipped on the next call (``--force`` runs it again), an unfinished one
  resumes (``msnoise db upgrade`` first, then jobs left In progress go back
  to To do);
- Ctrl-C stops after writing the summary; call again to continue.

The workflow runs with ``msnoise utils run-workflow``, in HPC mode: each step
finishes before the jobs of the next one are created in one go.

On the terminal: one line per project, the warnings, errors and summary
lines of each set-up step (download, scan, job creation; their INFO lines
stay in ``run.log``), and MSNoise's progress bars for the archive scan and the
workflow (step logs in ``<project>/logs/``); ``-v`` shows every line and MSNoise's debug
messages. With ``--quiet`` or without a terminal (cron), everything goes to
``<project>/run.log``.

The summary (``WORKDIR/summary.md`` and ``summary.json``) lists, per project,
the MSNoise version, wall time, job counts per step and flag, and the log.
"""
import argparse
import datetime as dt
import json
import os
import pathlib
import re
import shutil
import subprocess
import sys
import time
import urllib.parse

import yaml

ROOT = pathlib.Path(__file__).resolve().parent.parent
MSNOISE = [sys.executable, "-c",
           "import sys; sys.argv[0] = 'msnoise'; "
           "from msnoise.scripts.msnoise import run; run()"]

_INIT = r"""
import json, os, sys
from msnoise.s00_installer import main
from msnoise.core.config import check_project_yaml, create_project_from_yaml
from msnoise.core.db import connect
import yaml
a = json.loads(sys.argv[1])
doc = yaml.safe_load(open(a["yaml"]))
problems = check_project_yaml(doc)
if problems:
    sys.exit("project file: " + "; ".join(problems))
if a["tech"] != 1:
    from sqlalchemy.engine import URL
    from sqlalchemy_utils import database_exists, drop_database
    host, _, port = a["host"].partition(":")
    url = URL.create("postgresql+psycopg2" if a["tech"] == 3 else "mysql+pymysql",
                     username=a["user"], password=os.environ.get("MSNOISE_DB_PASSWORD"), host=host,
                     port=int(port) if port else None, database=a["database"])
    if database_exists(url):
        if not a["fresh"]:
            sys.exit(f"database {a['database']!r} exists already but this folder has no "
                     "db.ini: run with --fresh to start it again (drops it)")
        drop_database(url)
        print(f"dropped database {a['database']!r} (--fresh)")
# the password comes in the environment (MSNOISE_DB_PASSWORD), not in argv;
# MSNoise then stores an empty one in db.ini and reads the variable
if main(a["tech"], hostname=a["host"], username=a["user"],
        password=os.environ.get("MSNOISE_DB_PASSWORD") or None,
        database=a["database"], prefix="") != 0:
    sys.exit("database initialisation failed")
db = connect()
created, warnings = create_project_from_yaml(db, a["yaml"])
for w in warnings:
    print("warning:", w)
print("created:", ", ".join(created))
"""


# the registry schema's patterns, checked here too: these names become folder
# and database names (``--fresh`` deletes the folder)
_NAMES = {"id": re.compile(r"^[A-Za-z0-9_]+$"),
          "file": re.compile(r"^project_(paper|recommended)(_[a-z0-9]+)?\.yaml$"),
          "variant": re.compile(r"^(paper|recommended)$"),
          "site": re.compile(r"^[a-z0-9]*$")}


def projects(kinds, only, variants):
    """(kind, id, run) of every project file of the registry, filtered."""
    reg = yaml.safe_load((ROOT / "registry.yaml").read_text(encoding="utf-8"))
    for kind in kinds:
        for entry in reg.get(kind) or []:
            if only and entry["id"] not in only:
                continue
            for run in entry.get("projects") or []:
                bad = [k for k, v in (("id", entry["id"]), ("file", run.get("file", "")),
                                      ("variant", run.get("variant", "")),
                                      ("site", run.get("site") or ""))
                       if not _NAMES[k].match(str(v))]
                if bad:
                    raise ValueError(f"registry.yaml {entry['id']!r}: invalid {', '.join(bad)}")
                if "all" in variants or run.get("variant") in variants:
                    yield kind, entry["id"], run


def _inside(path, root):
    """*path*, refused unless inside *root* (resolved)."""
    path = pathlib.Path(path).resolve()
    if not path.is_relative_to(pathlib.Path(root).resolve()):
        raise ValueError(f"{path} is outside {root}")
    return path


def _write_atomic(path, text):
    """Write *text* to *path* through a temporary file (a crash leaves the
    previous content, never a truncated file)."""
    path = pathlib.Path(path)
    tmp = path.with_name(path.name + ".tmp")
    tmp.write_text(text, encoding="utf-8")
    os.replace(tmp, path)


def db_args(url, database):
    """Arguments of the MSNoise installer for *url* (None: SQLite)."""
    if not url or url == "sqlite":
        return {"tech": 1, "host": None, "user": None, "database": None}
    u = urllib.parse.urlparse(url)
    tech = {"mysql": 2, "postgresql": 3, "postgres": 3}[u.scheme.split("+")[0]]
    host = u.hostname + (f":{u.port}" if u.port else "")
    return {"tech": tech, "host": host, "user": u.username,
            "database": database}


ECHO = False      # also print the output of the other steps (set by main)
VERBOSE = False   # msnoise -v (DEBUG)
_ROUTINE = re.compile(r"\d{4}-\d\d-\d\d \d\d:\d\d:\d\d (INFO|DEBUG) ")   # log lines kept in run.log only


def msnoise(args, cwd, log, threads=None, bars=False):
    """Run one msnoise command in *cwd*; its output goes to *log* (and to the
    terminal with ECHO), or, with *bars*, to the terminal (MSNoise progress
    bars, step logs in cwd/logs)."""
    cmd = (MSNOISE + (["-v"] if VERBOSE else [])
           + (["-t", str(threads)] if threads and threads > 1 else []) + args)
    if bars:
        with open(log, "a", encoding="utf-8") as fh:
            fh.write(f"\n$ msnoise {' '.join(args)}   (progress on the terminal, "
                     f"step logs in logs/)\n")
        return subprocess.run(cmd, cwd=cwd).returncode
    env = dict(os.environ, MSNOISE_PROGRESS="0")
    with open(log, "a", encoding="utf-8") as fh:
        fh.write(f"\n$ msnoise {' '.join(args)}\n")
        fh.flush()
        if not ECHO:
            return subprocess.run(cmd, cwd=cwd, stdout=fh, stderr=subprocess.STDOUT,
                                  env=env).returncode
        print(f"    $ msnoise {' '.join(args)}", flush=True)
        p = subprocess.Popen(cmd, cwd=cwd, stdout=subprocess.PIPE,
                             stderr=subprocess.STDOUT, env=env, text=True,
                             encoding="utf-8", errors="replace")
        for line in p.stdout:   # to the log; to the terminal unless INFO/DEBUG
            fh.write(line)
            if VERBOSE or not _ROUTINE.match(line):
                print("      " + line, end="", flush=True)
        return p.wait()


def used_stations(cwd):
    """``NET.STA`` of the stations used by the project (sorted; [] if unknown)."""
    code = ("import json; from msnoise.core.db import connect; "
            "from msnoise.msnoise_table_def import Station; "
            "print(json.dumps(sorted(f'{s.net}.{s.sta}' for s in "
            "connect().query(Station).filter(Station.used == 1))))")
    r = subprocess.run([sys.executable, "-c", code], cwd=cwd, capture_output=True, text=True)
    try:
        return json.loads(r.stdout.strip().splitlines()[-1])
    except (IndexError, ValueError):
        return []


def _covers(done, want):
    """A download recorded in the raw cache covers this request (dates,
    stations and components)."""
    comps = lambda c: set(str(c).replace(" ", "").upper().split(",")) - {""}
    return (done["start"] <= want["start"] and done["end"] >= want["end"]
            and set(want["stations"]) <= set(done["stations"])
            and (not comps(done["components"])
                 or comps(want["components"]) and comps(want["components"]) <= comps(done["components"])))


def download_with_bar(args, cwd, log, sds, estimate=None):
    """``msnoise utils download`` with a progress bar: day files in *sds*
    against the intervals the downloader announces (output in *log*); until
    it does, against *estimate* (days × stations)."""
    import re
    try:
        from rich.progress import (BarColumn, MofNCompleteColumn, Progress,
                                   TextColumn, TimeElapsedColumn, TimeRemainingColumn)
    except ImportError:
        return msnoise(args, cwd, log)
    with open(log, "a", encoding="utf-8") as fh:
        fh.write(f"\n$ msnoise {' '.join(args)}\n")
        fh.flush()
        pos = fh.tell()
        proc = subprocess.Popen(MSNOISE + (["-v"] if VERBOSE else []) + args, cwd=cwd,
                                stdout=fh, stderr=subprocess.STDOUT,
                                env=dict(os.environ, MSNOISE_PROGRESS="0"))
        cols = (TextColumn("    download"), BarColumn(), MofNCompleteColumn(),
                TextColumn("day files"), TimeElapsedColumn(), TimeRemainingColumn())
        pat = re.compile(r"Status for (\d+) time intervals/channels before downloading")
        totals = {}
        with Progress(*cols, transient=False) as bar:
            task = bar.add_task("download", total=None)
            while proc.poll() is None:
                with open(log, encoding="utf-8", errors="replace") as rd:
                    rd.seek(pos)
                    for i, m in enumerate(pat.finditer(rd.read())):
                        totals[i] = int(m.group(1))
                n = sum(1 for f in pathlib.Path(sds).rglob("*") if f.is_file())
                total = sum(totals.values()) or estimate or None
                bar.update(task, total=total, completed=min(n, total or n))
                time.sleep(2)
            if totals:
                bar.update(task, completed=sum(totals.values()))
        return proc.returncode


def job_counts(cwd):
    """{step: {flag: n}} read with the project's own connection."""
    code = ("import json; from msnoise.core.db import connect; "
            "from msnoise.msnoise_table_def import Job; from sqlalchemy import func; "
            "db = connect(); out = {}\n"
            "for s, f, n in db.query(Job.jobtype, Job.flag, func.count(Job.ref))"
            ".group_by(Job.jobtype, Job.flag): out.setdefault(s, {})[f] = n\n"
            "print(json.dumps(out))")
    r = subprocess.run([sys.executable, "-c", code], cwd=cwd, capture_output=True, text=True)
    try:
        return json.loads(r.stdout.strip().splitlines()[-1])
    except (IndexError, ValueError):
        return {}


_POINT = """
import sys
from pathlib import Path
from msnoise.core.db import connect
from msnoise.core.fdsn import is_remote_source
from msnoise.core.stations import add_data_source
from msnoise.msnoise_table_def import DataSource, Station
sds, db = Path(sys.argv[1]).resolve(), connect()
local = [d for d in db.query(DataSource) if d.uri and not is_remote_source(d.uri)
         and Path(d.uri).expanduser().resolve() == sds]
ds = local[0] if local else add_data_source(db, "local", uri=str(sds))
remote = {d.ref for d in db.query(DataSource) if is_remote_source(d.uri)}
for s in db.query(Station):
    if s.used and (s.data_source_id or 1) in remote:
        s.data_source_id = ds.ref
db.commit()
"""   # what msnoise utils download does after downloading: stations read the archive

_SHARE = """
import os, sys
from msnoise.core.db import connect
from msnoise.msnoise_table_def import Job, WorkflowStep
root, db, n = sys.argv[1], connect(), 0
for j in (db.query(Job).join(WorkflowStep, Job.step_id == WorkflowStep.step_id)
          .filter(WorkflowStep.category == "preprocess", Job.flag == "T")):
    if os.path.isfile(os.path.join(root, j.day, j.pair + ".mseed")):
        j.flag, n = "D", n + 1
db.commit()
print(n)
"""


def preprocess_signature(doc, stations):
    """What decides the preprocessed days: equal for two runs, they can share them."""
    pre = {k: v for k, v in (doc.get("preprocess_1") or {}).items()
           if k not in ("after", "preprocess_store")}
    g = doc.get("global_1") or {}
    return {"preprocess": pre, "start": str(g.get("startdate")), "end": str(g.get("enddate")),
            "data_sources": doc.get("data_sources"), "stations": stations}


def share_preprocessed(folder, doc, sig, log):
    """Link the preprocessed days of another finished run of the same paper
    with the same preprocessing (``preprocess.json`` in its folder) and mark
    the preprocess jobs whose day file is there Done. Returns the run used."""
    out_dir = folder / str((doc.get("global_1") or {}).get("output_folder", "OUTPUT"))
    target = out_dir / "preprocess_1" / "_output"
    if target.exists() or target.is_symlink():
        return None
    for other in sorted(folder.parent.iterdir()):
        info = other / "preprocess.json"
        if other == folder or not info.exists():
            continue
        done = json.loads(info.read_text(encoding="utf-8"))
        src = pathlib.Path(done["path"])
        if (done["signature"] != sig or not src.is_dir()
                or not src.resolve().is_relative_to(folder.parent.resolve())):
            continue   # another paper's run only, inside this workdir
        target.parent.mkdir(parents=True, exist_ok=True)
        target.symlink_to(src.resolve(), target_is_directory=True)
        r = subprocess.run([sys.executable, "-c", _SHARE, str(target)], cwd=folder,
                           capture_output=True, text=True)
        msg = (f"preprocessed days of the {other.name} run (same preprocessing): "
               f"{r.stdout.strip() or 0} preprocess job(s) marked Done, {target} -> {src}")
        with open(log, "a", encoding="utf-8") as fh:
            fh.write(msg + "\n" + r.stderr)
        if ECHO:
            print("    " + msg, flush=True)
        return other.name
    return None


def run_one(kind, pid, run, a, version):
    name = run["variant"] + (f"_{run['site']}" if run.get("site") else "")
    folder = _inside(pathlib.Path(a.workdir, pid, name), a.workdir)
    yml = ROOT / kind / pid / run["file"]
    log = folder / "run.log"
    out = {"id": pid, "run": name, "file": f"{kind}/{pid}/{run['file']}",
           "folder": str(folder), "msnoise": version}
    if a.dry_run:
        out["status"] = "dry-run"
        return out
    if a.fresh and folder.exists():
        shutil.rmtree(folder)
    folder.mkdir(parents=True, exist_ok=True)
    t0 = time.time()
    doc = yaml.safe_load(yml.read_text(encoding="utf-8"))
    g = doc.get("global_1") or {}
    start, end = str(g.get("startdate")), str(g.get("enddate"))

    bars = sys.stdout.isatty() and not a.quiet

    def step(args, threads=None, bars=False):
        if msnoise(args, folder, log, threads, bars=bars) != 0:
            raise RuntimeError(f"msnoise {' '.join(args)} failed (see {log})")

    try:
        if not (folder / "db.ini").exists():
            dbname = f"{a.db_prefix}{pid}_{name}".lower()
            init = dict(db_args(a.db, dbname), yaml=str(yml), fresh=a.fresh)
            with open(log, "a", encoding="utf-8") as fh:
                r = subprocess.run([sys.executable, "-c", _INIT, json.dumps(init)],
                                   cwd=folder, stdout=fh, stderr=subprocess.STDOUT)
            if r.returncode:
                raise RuntimeError(f"project creation failed (see {log})")
            if a.keep_preprocessed:
                step(["config", "set", "preprocess.preprocess_store", "Y"])
            remote = any(str(s.get("uri", "")).startswith("fdsn") or "://" in str(s.get("uri", ""))
                         for s in doc.get("data_sources") or [])
            if a.raw_cache and remote:
                sds = _inside(pathlib.Path(a.raw_cache, pid, "SDS"), a.raw_cache)
                sds.mkdir(parents=True, exist_ok=True)
                # downloads done for this paper (any run): skip one that covers this run
                record = sds.parent / "downloads.json"
                done = json.loads(record.read_text()) if record.exists() else []
                stations = used_stations(folder)
                want = {"run": name, "start": start, "end": end, "stations": stations,
                        "components": (doc.get("preprocess_1") or {}).get("preprocess_components", "")}
                # no station list (query failed): unknown, never "covered"
                hit = next((d for d in done if stations and _covers(d, want)), None)
                if hit:
                    msg = (f"raw data already in {sds} (downloaded for the "
                           f"{hit['run']} run): no download")
                    with open(log, "a", encoding="utf-8") as fh:
                        fh.write(msg + "\n")
                    if ECHO:
                        print("    " + msg, flush=True)
                    with open(log, "a", encoding="utf-8") as fh:
                        if subprocess.run([sys.executable, "-c", _POINT, str(sds)], cwd=folder,
                                          stdout=fh, stderr=subprocess.STDOUT).returncode:
                            raise RuntimeError(f"pointing the stations to {sds} failed (see {log})")
                elif ECHO:   # a progress bar in a terminal
                    days = (dt.date.fromisoformat(end[:10]) - dt.date.fromisoformat(start[:10])).days + 1
                    if download_with_bar(["utils", "download", "--sds-path", str(sds)],
                                         folder, log, sds,
                                         estimate=days * max(len(stations), 1)) != 0:
                        raise RuntimeError(f"msnoise utils download failed (see {log})")
                else:
                    step(["utils", "download", "--sds-path", str(sds)])   # skips files on disk
                if not hit and stations:
                    _write_atomic(record, json.dumps(done + [want], indent=1))
                step(["scan-archive", "--init"], bars=bars)
                step(["new-jobs", "--init"])
            elif remote:
                # day steps fed by the data: preprocess, psd, amplitude
                for cat in ("preprocess", "psd", "amplitude"):
                    if any(k.rsplit("_", 1)[0] == cat for k in doc):
                        step(["utils", "create-jobs", cat, "--date-range", start, end])
            else:
                step(["scan-archive", "--init"], bars=bars)
                step(["new-jobs", "--init"])
            if a.keep_preprocessed:
                shared = share_preprocessed(folder, doc, preprocess_signature(
                    doc, used_stations(folder)), log)
                if shared:
                    out["preprocessed_from"] = shared
        else:
            # an existing project: parameters added to MSNoise since it was
            # created get their default (missing rows made jobs fail)
            step(["db", "upgrade"])
            if a.rerun_from:
                step(["reset", a.rerun_from, "-a", "-d"])
            else:
                for cat in ("preprocess", "psd", "amplitude"):   # jobs left In progress
                    if any(k.rsplit("_", 1)[0] == cat for k in doc):
                        msnoise(["reset", cat, "-d"], folder, log)
        rc = msnoise(["utils", "run-workflow", "--hpc", "--on-failure", "continue"],
                     folder, log, a.threads, bars=bars)
        out["status"] = "ok" if rc == 0 else f"run-workflow exit {rc}"
        if rc == 0:
            counts = job_counts(folder)
            n_done = sum(c.get("D", 0) for c in counts.values())
            n_fail = sum(c.get("F", 0) for c in counts.values())
            if not n_done or n_fail:   # e.g. no data found: not a validated run
                out["status"] = f"done with {n_done} Done, {n_fail} Failed job(s)"
        pre_dir = folder / str(g.get("output_folder", "OUTPUT")) / "preprocess_1" / "_output"
        if rc == 0 and a.keep_preprocessed and pre_dir.is_dir() and not pre_dir.is_symlink():
            _write_atomic(folder / "preprocess.json", json.dumps({   # for share_preprocessed
                "path": str(pre_dir.resolve()),
                "signature": preprocess_signature(doc, used_stations(folder))}, indent=1))
        if a.export and rc == 0:
            dest = _inside(pathlib.Path(a.export, f"{pid}_{name}"), a.export)
            args = ["project", "export", "--output-dir", str(dest)]
            for lv in a.levels:
                args += ["--level", lv]
            step(args)
            pointer = dest / "bundle_pointer.yaml"
            text = pointer.read_text(encoding="utf-8") if pointer.exists() else ""
            for f in dest.glob("level_*.tar.zst"):   # <id>_<run>_<level>.tar.zst, as on Zenodo
                new = f"{pid}_{name}_{f.name[len('level_'):]}"
                f.rename(dest / new)
                text = text.replace(f.name, new)
            if text:
                pointer.write_text(text, encoding="utf-8")
            out["export"] = str(dest)
    except RuntimeError as e:
        out["status"] = str(e)
    out["wall_s"] = round(time.time() - t0)
    out["jobs"] = job_counts(folder) if (folder / "db.ini").exists() else {}
    return out


def summary_md(rows, started):
    lines = [f"# MRP run {started}", "",
             "| Project | Run | Status | Wall | Jobs (D / F / T / I) |",
             "|---|---|---|---|---|"]
    for r in rows:
        tot = {f: sum(v.get(f, 0) for v in r.get("jobs", {}).values()) for f in "DFTI"}
        wall = str(dt.timedelta(seconds=r.get("wall_s", 0)))
        lines.append(f"| {r['id']} | {r['run']} | {r['status']} | {wall} | "
                     f"{tot['D']} / {tot['F']} / {tot['T']} / {tot['I']} |")
    return "\n".join(lines) + "\n"


def main(argv=None):
    p = argparse.ArgumentParser(description=__doc__.split("\n")[0],
                                formatter_class=argparse.RawDescriptionHelpFormatter)
    p.add_argument("workdir", help="folder of the projects (one sub-folder each)")
    p.add_argument("--only", nargs="+", metavar="ID", help="paper / example ids")
    p.add_argument("--variant", nargs="+", default=["all"],
                   choices=["all", "paper", "recommended"])
    p.add_argument("--kind", nargs="+", default=["papers", "examples"],
                   choices=["papers", "examples"])
    p.add_argument("--db", default="sqlite", metavar="URL",
                   help="sqlite (default), or mysql://user@host[:port] / "
                        "postgresql://user@host[:port] (MSNoiseDB): one database "
                        "per project; password in the URL or MRP_DB_PASSWORD")
    p.add_argument("--db-prefix", default="mrp_", help="database name prefix")
    p.add_argument("-t", "--threads", type=int, default=1,
                   help="workers per step (above 2: use a server database)")
    p.add_argument("--raw-cache", metavar="DIR",
                   help="download the raw data once into DIR/<id>/SDS")
    p.add_argument("--keep-preprocessed", action="store_true",
                   help="store the preprocessed days (for --rerun-from cc)")
    p.add_argument("--rerun-from", metavar="STEP",
                   help="existing projects: reset STEP and everything after it")
    p.add_argument("--fresh", action="store_true",
                   help="delete the project folders first, and their databases on "
                        "a server (not the raw cache)")
    p.add_argument("--export", metavar="DIR", help="export bundles into DIR")
    p.add_argument("--levels", nargs="+", default=["dvv"],
                   help="levels to export (default: dvv)")
    p.add_argument("--force", action="store_true",
                   help="run again the projects already ok in the summary")
    p.add_argument("--quiet", action="store_true",
                   help="only one line per project on the terminal; everything "
                        "else into run.log")
    p.add_argument("-v", "--verbose", action="store_true",
                   help="MSNoise debug messages (msnoise -v)")
    p.add_argument("--dry-run", action="store_true", help="list the projects only")
    a = p.parse_args(argv)

    # database password: in the environment of every msnoise command
    # (MSNOISE_DB_PASSWORD), never in a command line or in db.ini
    if a.db and a.db != "sqlite":
        pw = (urllib.parse.urlparse(a.db).password
              or os.environ.get("MRP_DB_PASSWORD") or os.environ.get("MSNOISE_DB_PASSWORD"))
        if not pw:
            sys.exit("--db: no password (in the URL, MRP_DB_PASSWORD or MSNOISE_DB_PASSWORD)")
        os.environ["MSNOISE_DB_PASSWORD"] = pw
    global ECHO, VERBOSE
    ECHO = sys.stdout.isatty() and not a.quiet
    VERBOSE = a.verbose
    import msnoise
    version = getattr(msnoise, "__version__", "?")
    started = dt.datetime.now().strftime("%Y-%m-%d %H:%M")
    todo = list(projects(a.kind, a.only, a.variant))
    if not todo:
        sys.exit("No project file matches.")
    work = pathlib.Path(a.workdir)
    work.mkdir(parents=True, exist_ok=True)
    if not a.dry_run:
        try:                     # one run per workdir: two would race on the summary
            import fcntl
            lock = open(work / ".run_projects.lock", "w")
            fcntl.flock(lock, fcntl.LOCK_EX | fcntl.LOCK_NB)
        except ImportError:      # Windows: no lock
            pass
        except OSError:
            sys.exit(f"{work}: another run_projects.py is running there")
    state_file = work / "summary.json"
    try:
        state = {(r["id"], r["run"]): r for r in json.loads(state_file.read_text())}
    except (OSError, ValueError):
        state = {}

    def save():
        if a.dry_run:
            return
        rows = list(state.values())
        _write_atomic(state_file, json.dumps(rows, indent=1))
        _write_atomic(work / "summary.md", summary_md(rows, started))

    t_all = time.time()
    for i, (kind, pid, run) in enumerate(todo, 1):
        name = run["variant"] + (f"_{run['site']}" if run.get("site") else "")
        key = (pid, name)
        done = i - 1
        eta = (f", about {dt.timedelta(seconds=round((time.time() - t_all) / done * (len(todo) - done)))} left"
               if done else "")
        prev = state.get(key, {}).get("status")
        if prev == "ok" and not (a.force or a.fresh or a.rerun_from or a.export or a.dry_run):
            print(f"[{i}/{len(todo)}] {pid} {name}: ok in an earlier run, skipped", flush=True)
            continue
        print(f"\n[{i}/{len(todo)}] {pid} {name} ({run['file']}){eta}", flush=True)
        try:
            state[key] = run_one(kind, pid, run, a, version)
        except KeyboardInterrupt:
            state[key] = {"id": pid, "run": name, "status": "interrupted", "msnoise": version}
            save()
            print("\nInterrupted: summary written; run the same command to continue.")
            return 130
        except Exception as e:   # noqa: BLE001 - one project must not stop the others
            state[key] = {"id": pid, "run": name, "status": f"error: {e!r}", "msnoise": version}
        print(f"    → {state[key]['status']}", flush=True)
        save()
    rows = [state[k] for k in state]
    print("\n" + summary_md(rows, started))
    return 0 if all(r["status"] in ("ok", "dry-run") for r in rows) else 1


if __name__ == "__main__":
    sys.exit(main())
