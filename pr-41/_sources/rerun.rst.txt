Run a paper again
=================

Every paper folder holds the MSNoise project file of its processing:
stations, period, data source and every parameter. MSNoise creates a project
from it in one command, gets the waveforms from FDSN, and runs the workflow.

1. Create the project
---------------------

.. code-block:: sh

    git clone https://github.com/ROBelgium/MSNoise_Reproducible_Papers
    mkdir lassen && cd lassen
    msnoise db init --from-yaml ../MSNoise_Reproducible_Papers/papers/2016_Taira_Lassen/project_paper.yaml

or from Python, without the clone:

.. code-block:: python

    from msnoise.papers import MRP
    paper = MRP().get_paper("2016_Taira_Lassen")
    print(paper.project_file(variant="recommended"))   # path of the YAML in the cache

- ``project_paper.yaml`` is the paper's processing; ``project_recommended.yaml``
  the same data with current MSNoise practice (:doc:`concepts`). Papers with
  several datasets have one file per site (``project_paper_<site>.yaml``).
- The import checks the whole file first and stops on an unknown key, an
  invalid value or a broken workflow link.
- The stations come from the FDSN station service named in the file
  (``stations: station_endpoint``), with their responses.

2. Check it
-----------

.. code-block:: sh

    msnoise config check              # parameters that work against each other
    msnoise config show-workflow-graph

``config check`` also estimates the disk the run will need. A paper page
lists the period, bands and moving stacks of each run.

3. Run it
---------

.. code-block:: sh

    msnoise utils create-jobs preprocess --date-range 2012-01-01 2016-06-30
    msnoise -t 4 utils run-workflow

- With an FDSN data source and ``preprocess: preprocess_store: N``, each day is downloaded, preprocessed and correlated in
  memory: nothing is stored but the correlations.
- With a local archive, set the data source to it instead
  (``msnoise datasource set local --uri /data/SDS --structure SDS``), then
  ``msnoise scan-archive --init && msnoise new-jobs --init``.
- ``-t N`` runs N workers; with SQLite keep it at 1–2, or use MySQL /
  PostgreSQL for more.
- A run stopped half-way resumes with the same command: ``msnoise reset
  <step>`` first puts the jobs left *In progress* back to *To do*.

For scale: the UnderVolc paper run (21 stations, 210 pairs, 22 months, one
band) took about 3.5 h on 2 cores, FDSN download included, and 16 GB of disk.

4. Compare with the published result
------------------------------------

Each run listed on a paper page has a *Validated with* (MSNoise version,
date) and a *Result* column: the numbers to compare with. Then:

.. code-block:: python

    from msnoise.project import MSNoiseProject
    p = MSNoiseProject.from_current(".")
    for res in p.list("mwcs_dtt_dvv"):
        print(res.lineage_names[2], res.get_dvv(pair_type="CC", components="ZZ"))

Differences of a few 0.01 % between MSNoise versions are expected: the
recommended run follows the current defaults, and fixes in MSNoise change
some values (the MSNoise release notes list them).

Run the whole registry
----------------------

``scripts/run_projects.py`` runs every project file of the registry (or a
selection) with the installed MSNoise, one project folder each, and keeps
them for the next time: for a maintainer's server, to check the registry
after an MSNoise change, or to make the bundles.

.. code-block:: sh

    git clone https://github.com/ROBelgium/MSNoise_Reproducible_Papers
    cd MSNoise_Reproducible_Papers
    python scripts/run_projects.py /data/mrp --dry-run          # what would run

    # PostgreSQL (MSNoiseDB): one database per project, 8 workers,
    # raw data downloaded once, preprocessed days kept
    export MRP_DB_PASSWORD=...
    python scripts/run_projects.py /data/mrp \
        --db postgresql://msnoise@localhost:5099 -t 8 \
        --raw-cache /data/mrp_raw --keep-preprocessed

    # after an MSNoise change: redo cross-correlation and after
    python scripts/run_projects.py /data/mrp --rerun-from cc

    # bundles <id>_<run>_<level>.tar.zst and their bundle_pointer.yaml
    python scripts/run_projects.py /data/mrp --export /data/bundles --levels dvv stack

- Selection: ``--only <id> …``, ``--variant paper|recommended``,
  ``--kind papers|examples``.
- Project after project, fail-safe: an error in one project is recorded and
  the next one starts; the summary (``summary.md``, ``summary.json``) is
  written after each project. A project already ``ok`` is skipped on the next
  call (``--force`` to run it again); an unfinished one resumes; Ctrl-C stops
  cleanly. ``--fresh`` starts the projects again from scratch: folders and, on a
  server, their databases (the raw cache stays).
- In a terminal the archive scan and each step show MSNoise's progress bars; otherwise
  (``--quiet``, cron) everything goes to ``<project>/run.log``.
- Data: by default each day is streamed from FDSN and not stored;
  ``--raw-cache DIR`` downloads the raw data once into ``DIR/<id>/SDS``
  (later runs read it from there); ``--keep-preprocessed`` stores the
  preprocessed days in the project, so ``--rerun-from cc`` skips both
  download and preprocessing. Runs of the same paper share both: a run whose
  dates and stations were already downloaded downloads nothing, and one with
  the same preprocessing (section, dates, data sources, stations) reads the
  first run's preprocessed days. Check the disk first: ``msnoise config check``
  estimates each project's outputs.
