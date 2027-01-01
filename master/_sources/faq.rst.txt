Questions
=========

Which file should I start from?
    ``project_recommended.yaml`` for new work, ``project_paper.yaml`` to
    reproduce the paper's figures. When a paper has only the paper file, it
    has not been run with current MSNoise defaults yet.

My numbers differ from the paper.
    Compare first with the *Result* line of the run on the paper page: it is
    what MSNoise gave on that data. Differences with the paper itself come
    from data (station gaps, a different archive, responses), parameters
    the paper does not give (listed in the comments of the project file) and
    method changes since the paper (the MSNoise release notes list those
    that change results).

The download fails.
    Bundles come from Zenodo (HTTPS) or the ROB FTP server: a network that
    blocks FTP cannot download the FTP ones. ``bundle_pointer.yaml`` gives the
    URL: download the file by other means and open it with
    ``MSNoiseProject.from_archive(path)``.

``db init --from-yaml`` stops with an error.
    The project file uses a parameter name of another MSNoise version, or a
    value the parameter does not accept. The message lists every problem;
    ``msnoise config explain <name>`` gives the meaning and the accepted
    values of a parameter. Report it as an issue on the repository.

How do I cite a reproduction?
    Cite the paper, MSNoise (Lecocq et al., 2014) and, for a bundle, its DOI
    when it has one.

Where are the MSNoise docs?
    `docs.msnoise.org <https://docs.msnoise.org/latest/>`_; reading results:
    `results <https://docs.msnoise.org/latest/results.html>`_; the registry
    client: `papers <https://docs.msnoise.org/latest/papers.html>`_.
