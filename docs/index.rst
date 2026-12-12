MSNoise Reproducible Papers
===========================

Published ambient-noise studies, each with the MSNoise project file that
reproduces its processing, and, where they are published, the results at
several stages of the workflow. Reuse a result in a few lines of Python, run
the paper again on its data, or compare the paper's processing with what
MSNoise recommends today.

Start here
----------

.. rst-class:: start-paths

- **Use a published result**

  :doc:`reuse`: download the dv/v or the stacks of a paper and read them
  with ``MSNoiseProject``, without running anything.

- **Run a paper again**

  :doc:`rerun`: create a project from its ``project_paper.yaml``, get the
  data from FDSN and run the workflow; compare with the result in its page.

- **Paper or recommended?**

  :doc:`concepts`: the two runs of a paper, data levels and bundles, and
  what *validated* means.

- **Add a paper or an example**

  :doc:`contributing`: the files of a paper folder, the checks run on a pull
  request, and how to publish data bundles.

How these pages are organised
-----------------------------

Getting started
    Using results, running a paper again, the concepts, questions.
Papers
    One page per paper: the reference, the processing at a glance, its runs
    (workflow graphs and the parameters that differ between the paper and
    the recommended run), data bundles and notebooks.
Examples
    Case studies, small tests and tutorial data that are not paper
    reproductions.
Contributing
    Adding a paper, an example or a data bundle.

The MSNoise documentation is at `docs.msnoise.org <https://docs.msnoise.org/latest/>`_;
its `papers page <https://docs.msnoise.org/latest/papers.html>`_ describes the Python client used here.

.. toctree::
   :maxdepth: 1
   :caption: Getting started

   reuse
   rerun
   concepts
   faq

.. toctree::
   :maxdepth: 1
   :caption: Examples and contributing

   examples_index
   contributing

.. include:: papers_index.rst

.. include:: _papers_toctree.rst
