Concepts
========

The paper run and the recommended run
-------------------------------------

A paper folder can hold two project files for the same data:

``project_paper.yaml``
    The paper's processing, parameter by parameter. Its values do not
    change; when MSNoise renames a parameter, only the name changes (with a
    comment). Use it to reproduce the published figures.

``project_recommended.yaml``
    The same stations, period, frequency bands, lag window and reference,
    processed with what MSNoise recommends today (its defaults, plus
    stretching and the wavelet method next to MWCS). It follows MSNoise and
    is run again when the recommendation changes. Use it as a starting
    point for new work on the same data.

Papers with several datasets have one file per site,
``project_paper_<site>.yaml`` and ``project_recommended_<site>.yaml``.
Each paper page shows the two workflows side by side and lists the
parameters that differ.

Validated
---------

``meta.yaml`` lists each project file with:

``validated_with``
    the MSNoise version (and commit) and the date of the last complete run
    of that file, from the data download to dv/v;
``result``
    one line on what that run gives, against the paper.

A paper is *validated* (✅ in the tables) when at least one of its runs went
through end to end. Project files that are not validated are imported by the
checks (``msnoise db init --from-yaml``) but were not run on their data.

Data levels and bundles
-----------------------

A *level* is the content of the MSNoise output folder up to one step of the
workflow, with the project file that made it:

===============  ==========================================================
Level            Holds
===============  ==========================================================
``preprocess``   preprocessed waveforms
``cc``           daily cross-correlations
``stack``        moving stacks and references
``mwcs``         MWCS (or stretching, wavelet) results per pair
``dvv``          dv/v per pair and per network
===============  ==========================================================

Each published level is one ``.tar.zst`` archive (a *bundle*), listed in the
paper's ``bundle_pointer.yaml`` with its size, its SHA-256, the run that
made it and, for Zenodo, its DOI. ``MRP().get_paper(...).get_project(level)``
downloads it, checks the SHA-256 and extracts it; a later level can be added
into the same folder.

- Bundles live outside the repository: on Zenodo (with a DOI) or the ROB
  FTP server. The repository holds no data files.
- The ``dvv`` level is small (a few MB) and enough for most comparisons.
  ``stack`` lets you rerun the dv/v steps with other parameters
  (``msnoise new-jobs --after stack``).

Examples
--------

``examples/`` holds case studies, small tests and tutorial data that are not
paper reproductions, with the same files minus ``citation.bib``. Examples of
kind *test* run every week against MSNoise master and must give the dv/v of
their ``expected_dvv.csv``.

Registry
--------

``registry.yaml`` at the root of the repository lists every paper and
example with its files. The MSNoise client downloads it once and caches it
with the files of the papers it opens.
