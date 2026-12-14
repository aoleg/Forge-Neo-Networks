"""Forge Neo: "Auto" follows the UI Preset dropdown.

Imported only on Forge Neo. The Forge modules are imported inside the functions, so the module itself imports
without Forge.
"""

from neo_networks import aliases

# the dropdown the browser reads, and what the bar calls its value
PRESET_INPUT = "#forge_ui_preset input"
PRESET_KIND = "UI Preset"
PRESET_FOLLOWS = "the preset"


def current_presets() -> list[tuple[str, str]]:
    """(name, architecture) of every UI preset, read on every request: other extensions add presets while they load.
    Since Forge Neo's presets rewrite the dropdown shows preset names, each with an architecture; before it the
    preset was the architecture."""
    from modules import shared
    from modules_forge import main_entry

    all_presets = getattr(main_entry, "ALL_PRESETS", None)
    if all_presets:
        return [(name, preset.arch) for name, preset in all_presets.items()]

    from modules_forge.presets import PresetArch

    disabled = set(getattr(shared.cmd_opts, "disable_preset", None) or ())
    return [(preset, preset) for preset in PresetArch.choices() if preset not in disabled]


def preset_data(first_level: list[str], alias_map: aliases.AliasMap) -> dict:
    """presets: the names the dropdown can show; matches: first-level folder -> the presets it belongs to."""
    presets = current_presets()
    return {
        "presets": [name for name, _arch in presets],
        "matches": aliases.match_named(first_level, presets, alias_map),
    }
