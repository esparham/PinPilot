"""Built-in data source plugins.

A data source produces values instead of driving hardware. It declares
``direction="source"``, ``interface="virtual"`` and ``pins=0``, so it reserves no
GPIO and appears under **Data sources** rather than **Hardware**.

Each plugin has a folder with a ``plugin.py`` declaration or a ``plugin.json``
package descriptor. The loader in :mod:`backend.plugins` discovers them at startup.
"""
