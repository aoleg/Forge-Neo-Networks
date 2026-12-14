"""reForge: "Auto" follows the family of the checkpoint chosen in the checkpoint dropdown.

reForge has no UI Preset. Every checkpoint has a family, the class of its ComfyUI model ("Krea2", "MOSSImage",
"SDXL"), known without loading it: native families are set on the checkpoint's info when the list is built, and the
others are in reForge's model index, read from the file header. reForge's own family controls follow the dropdown
in the same way, also in the "Load on Generation" mode, where the model is loaded only on Generate.

Imported only on reForge. The WebUI modules are imported inside the functions, so the module itself imports without
reForge.
"""

import os
import re

from neo_networks import aliases, families

PRESET_INPUT = "#setting_sd_model_checkpoint input"
PRESET_KIND = "checkpoint family"
PRESET_FOLLOWS = "the checkpoint"
# the browser asks here for the family of a checkpoint it has not seen yet
PRESET_LOOKUP = "./forge-neo-networks/family"

# realpath -> (mtime, family): a header is read once
_from_index: dict[str, tuple[float, str]] = {}


def route_dependencies() -> list:
    """reForge guards its own Extra Networks routes with the WebUI login (--gradio-auth); the extension's routes too."""
    from fastapi import Depends, Request
    from modules import ui

    check = getattr(ui, "require_webui_auth", None)
    if check is None:
        return []

    def _auth(request: Request):
        return check(request)

    return [Depends(_auth)]


def all_families() -> list[tuple[str, str]]:
    """(name, label) of every model class reForge knows. The classes are fixed at start, so this is cheap."""
    import comfy.supported_models
    from modules_forge import family_hints

    found = []
    for cls in comfy.supported_models.models:
        name = cls.__name__
        label = (family_hints.HINTS.get(name) or {}).get("label") or name
        found.append((name, label))
    return list(dict.fromkeys(found))


def family_of(info) -> str:
    """The family name of a checkpoint info, "" when it is not known."""
    family = getattr(info, "family", None)
    if family is not None:
        return getattr(family, "name", "") or ""

    filename = getattr(info, "filename", None)
    if not filename:
        return ""
    real = os.path.realpath(filename)
    try:
        mtime = os.path.getmtime(real)
    except OSError:
        return ""
    known = _from_index.get(real)
    if known and known[0] == mtime:
        return known[1]

    from modules_forge import model_index

    entry = model_index.index().get(real) or {}
    name = entry.get("cls") or ""
    _from_index[real] = (mtime, name)
    return name


_TRAILING_TAG = re.compile(r"\s*\[[^\]]*\]\s*$")


def find_checkpoint(text: str):
    """The checkpoint info for a dropdown text: a title, short title or name. A title saved with a hash or family tag
    that the list does not carry right now ("x.safetensors [a844ae30c4] [MOSSImage]" while the hash is not computed
    yet) is found by its name, as reForge itself finds it. No partial match: text typed into the dropdown is no
    checkpoint until it is a whole name."""
    from modules import sd_models

    while text:
        info = sd_models.checkpoint_aliases.get(text)
        if info is not None:
            return info
        shorter = _TRAILING_TAG.sub("", text)
        if shorter == text:
            break
        text = shorter
    return None


def lookup(checkpoint: str) -> dict:
    """known: the text is a checkpoint, as the dropdown shows it; family: "" if unknown."""
    info = find_checkpoint(checkpoint)
    if info is None:
        return {"known": False, "family": ""}
    return {"known": True, "family": family_of(info)}


def preset_data(first_level: list[str], alias_map: aliases.AliasMap) -> dict:
    """presets: every family; labels: family -> label where they differ; matches: folder -> families;
    selection: the family of the checkpoint in the settings now, so the bar is right on its first draw."""
    from modules import shared

    found = all_families()
    current = getattr(shared.opts, "sd_model_checkpoint", None) or ""
    answer = lookup(current)
    return {
        "presets": [name for name, _label in found],
        "labels": {name: label for name, label in found if label != name},
        "matches": families.match_all(first_level, found, alias_map),
        "selection": {current: answer["family"]} if answer["known"] else {},
        "preset_lookup": PRESET_LOOKUP,
    }
