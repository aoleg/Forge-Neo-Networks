"""Which WebUI the extension runs in, worked out once.

    "neo"      Forge Neo (sd-webui-forge-classic, neo branch): the top-level package `backend` imports.
    "reforge"  reForge (Panchovix): no `backend`, and `modules_forge.families` imports.
    None       anything else: the extension registers nothing.

The folder bar needs one thing from the host: what "Auto" follows. Forge Neo has a UI Preset dropdown, reForge has the
family of the checkpoint chosen in the checkpoint dropdown. host_neo.py and host_reforge.py give that, everything else
is the same on both.
"""

import importlib
from functools import lru_cache

NEO = "neo"
REFORGE = "reforge"


def _imports(name: str) -> bool:
    try:
        importlib.import_module(name)
    except Exception:
        return False
    return True


@lru_cache(maxsize=1)
def detect() -> str | None:
    if _imports("backend"):
        return NEO
    if _imports("modules_forge.families"):
        return REFORGE
    return None


def adapter():
    """The module for the host: preset_data(), PRESET_INPUT, PRESET_KIND, PRESET_FOLLOWS, and on reForge lookup(). None when the host
    is not supported."""
    found = detect()
    if found == NEO:
        from neo_networks import host_neo

        return host_neo
    if found == REFORGE:
        from neo_networks import host_reforge

        return host_reforge
    return None
