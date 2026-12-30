Development
===========

Build the documentation locally
-------------------------------

.. code-block:: shell

   python -m venv .venv
   source .venv/bin/activate
   pip install -r requirements-docs.txt
   python tools/verify_portfolio.py
   sphinx-build -W -b html docs/source docs/_build/html

Open ``docs/_build/html/index.html`` in a browser. The GitHub README and the
documentation use the committed preview assets, so a regular checkout can be
built without fetching any other project.

Regenerate the portfolio
------------------------

The ``portfolio/projects.json`` manifest records the repository, source
revision, original static image, animation and project description. Clone those
repositories inside a common workspace and check out the recorded revisions.

.. code-block:: shell

   python tools/build_portfolio.py --workspace /path/to/workspace
   python tools/verify_portfolio.py
   sphinx-build -W -b html docs/source docs/_build/html

The generator creates WebP thumbnails from the original stills and samples
24 frames from each project's actual animation to build the overview. Update
the manifest and regenerate after changing a source example. Each upstream
project retains its own license and attribution. The publication figures retain
the credits in :doc:`publications`.

Source
------

`Profile repository <https://github.com/AkarisDimitry/AkarisDimitry>`__.
The individual project repositories contain the installation instructions,
reusable APIs and reproduction scripts for their demonstrations.
