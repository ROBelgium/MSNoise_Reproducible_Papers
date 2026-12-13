import pathlib
import sys

# -- Path setup ---------------------------------------------------------------

ROOT = pathlib.Path(__file__).parent.parent
sys.path.insert(0, str(ROOT))

# -- Project info -------------------------------------------------------------

project = "MSNoise Reproducible Papers"
copyright = "2026, Thomas Lecocq"
author = "Thomas Lecocq et al."

# version is not semver here — use the registry paper count or leave blank
version = ""
release = ""

# -- General configuration ----------------------------------------------------

extensions = [
    "sphinx.ext.autodoc",
    "sphinx.ext.napoleon",
    "sphinx.ext.intersphinx",
    "sphinx.ext.viewcode",
    "sphinx.ext.graphviz",
    "numpydoc",
    "sphinxcontrib.jquery",
    "sphinx_copybutton",
    "nbsphinx",
    "sphinx_gallery.load_style",   # gallery CSS only — no gen_gallery
]

templates_path = ["_templates"]
exclude_patterns = ["_build", "Thumbs.db", ".DS_Store"]

graphviz_output_format = "svg"

intersphinx_mapping = {
    "python": ("https://docs.python.org/3", None),
}

# -- nbsphinx config ----------------------------------------------------------
# .pct.py files are Jupytext percent-format notebooks converted via jupytext.
# The docs CI runs them (MRP_EXECUTE_NOTEBOOKS=always), downloading the
# levels they need into a cached folder; locally they are not run by default.

nbsphinx_custom_formats = {
    ".pct.py": ["jupytext.reads", {"fmt": "py:percent"}],
}
import os
nbsphinx_execute      = os.environ.get("MRP_EXECUTE_NOTEBOOKS", "never")   # docs CI: always
nbsphinx_allow_errors = False   # a failing cell fails the build (-W)
nbsphinx_timeout      = 900   # a notebook needing a level above 1 GB is not run (gen_notebook_rst)

# -- autodoc ------------------------------------------------------------------

autodoc_default_options = {
    "members": True,
    "undoc-members": False,
    "show-inheritance": True,
}

# -- HTML output --------------------------------------------------------------

html_theme = "sphinx_rtd_theme"
html_theme_options = {
    "navigation_depth": 2,
}
html_title = "MSNoise Reproducible Papers"
html_logo = "_static/msnoise.png"
html_favicon = "_static/favicon.png"
html_static_path = ["_static"]
html_css_files = ["my-styles.css", "mrp.css"]   # the MSNoise stylesheet, then MRP additions
html_js_files = ["a11y.js"]
html_last_updated_fmt = "%Y-%m-%d %H:%M"   # "Last updated on …" in the footer, as in the MSNoise docs


def _build_context():
    import subprocess
    try:
        commit = subprocess.check_output(["git", "rev-parse", "HEAD"], cwd=ROOT,
                                         text=True).strip()
    except (OSError, subprocess.CalledProcessError):
        commit = ""
    try:
        import msnoise
        version = msnoise.__version__
    except Exception:  # noqa: BLE001 - the footer only
        version = "?"
    return {"mrp_commit": commit, "msnoise_version": version}


html_context = _build_context()
copybutton_prompt_text = r"\$ |>>> |\.\.\. "
copybutton_prompt_is_regexp = True

# -- numpydoc -----------------------------------------------------------------

numpydoc_show_class_members = False

# -- Pre-build hooks ----------------------------------------------------------

def setup(app):
    """Generate derived RST files before Sphinx reads sources."""
    import subprocess
    scripts = ROOT / "scripts"
    for script in ("gen_notebook_rst.py", "gen_papers_index.py", "gen_examples_index.py"):
        subprocess.check_call([sys.executable, str(scripts / script)])
