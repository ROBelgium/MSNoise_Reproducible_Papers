Use a published result
======================

Several papers publish their results as data bundles: archives of the
MSNoise output at one stage of the workflow (a *level*, see
:doc:`concepts`). Download one and read it with the MSNoise Python API,
without a database or a run.

Install
-------

.. code-block:: sh

    pip install msnoise pooch zstandard

MSNoise 2 needs Python 3.14 or later. The registry client is part of
MSNoise (``msnoise.papers``).

Download and read a level
-------------------------

.. code-block:: python

    from msnoise.papers import MRP

    mrp = MRP()
    mrp.list_papers()                        # the papers and their levels

    paper = mrp.get_paper("2016_Taira_Lassen")
    paper.info()                             # DOI, network, levels published
    project = paper.get_project("dvv")       # 2.5 MB, downloaded once

    res = project.list("stretching_dvv")[0]  # one result per lineage
    net = res.get_dvv(pair_type="CC", components="ZZ", mov_stack=("30D", "1D"))
    one = res.get_dvv_pair("LDH:LME", "ZZ", ("30D", "1D"))
    net["median"].plot()

- The archive is checked against its SHA-256 and extracted into the cache
  (``platformdirs.user_cache_dir("msnoise-mrp")``); the next call returns at
  once.
- ``get_project(["stack", "dvv"])`` puts several levels in one folder.
- A paper with several datasets takes ``project="<site>"``
  (e.g. ``project="ruapehu"``).
- A level that is not published raises ``LevelNotAvailable``: check
  ``paper.info()`` first.

What each result holds
----------------------

``project.list(category)`` returns one
``MSNoiseResult`` per lineage (one per frequency band,
per reference…). Its ``get_*`` methods depend on the step:

========================  ==============================================
Category                  Methods
========================  ==============================================
``stack``                 ``get_ccf()``, ``get_ref()``
``mwcs``, ``mwcs_dtt``    ``get_mwcs()``, ``get_mwcs_dtt()``
``*_dvv``                 ``get_dvv()`` (network), ``get_dvv_pairs()``,
                          ``get_dvv_pair()`` (one pair)
========================  ==============================================

The MSNoise documentation describes them:
`results <https://docs.msnoise.org/latest/results.html>`_ and the
`per-pair notebook <https://docs.msnoise.org/latest/notebooks/nb_dvv_pairs.html>`_.

Other sources
-------------

The same API reads a project of your own or an archive on disk:

.. code-block:: python

    from msnoise.project import MSNoiseProject

    project = MSNoiseProject.from_current("my_project")    # a folder with db.ini
    project = MSNoiseProject.from_archive("level_stack.tar.zst",
                                          project_dir="extracted")

Each paper page ends with the same snippet for its own levels; the
notebooks in a paper folder use it as their first cell.

Cache
-----

.. code-block:: python

    mrp.clear_cache("2016_Taira_Lassen")    # one paper
    mrp.clear_cache()                        # all of them
    MRP(force_refresh=True)                  # download the registry index again
