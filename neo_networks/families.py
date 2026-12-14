"""reForge: which first-level folders belong to a model family. Plain Python, no WebUI import.

reForge has no UI Preset. A checkpoint has a family instead: the class of its ComfyUI model, such as "Krea2",
"MOSSImage" or "SDXL", with a label such as "Krea 2". The same alias files as on Forge Neo decide the folders:

- A folder belongs to a family when its name is the family's name or label (case ignored).
- A line whose left side matches the family's name gives more folder patterns. The left side may use * and ?, so
  "wan* = ..." covers every Wan family. On Forge Neo such a line is not a preset and does nothing.
- A pattern "@name" takes in the folders of another line: the name itself and that line's patterns. This is how a
  family borrows the folders of a Forge Neo architecture: "krea2 = @krea" gives Krea 2 the folders "krea" and
  "krea-2". On Forge Neo "@" is an ordinary character and a pattern "@krea" matches no folder.
"""

from neo_networks.aliases import AliasMap, _compile


def _matches_patterns(folder: str, patterns: list[str], alias_map: AliasMap, seen: set[str]) -> bool:
    """Does the folder (case-folded) match one of these patterns, following "@name" to other lines once each?"""
    for pattern in patterns:
        if pattern.startswith("@"):
            ref = pattern[1:].strip()
            if ref and ref not in seen:
                seen.add(ref)
                if folder == ref or _matches_patterns(folder, alias_map.get(ref, []), alias_map, seen):
                    return True
        elif _compile(pattern).fullmatch(folder):
            return True
    return False


def _lines_for(name: str, alias_map: AliasMap) -> list[tuple[str, list[str]]]:
    """The lines whose left side matches the family name (case-folded)."""
    return [(key, patterns) for key, patterns in alias_map.items() if _compile(key).fullmatch(name)]


def _belongs(folder: str, name: str, label: str, lines: list[tuple[str, list[str]]], alias_map: AliasMap) -> bool:
    if folder == name or folder == label:
        return True
    return any(_matches_patterns(folder, patterns, alias_map, {key}) for key, patterns in lines)


def belongs(folder: str, name: str, label: str, alias_map: AliasMap) -> bool:
    """Does the first-level folder belong to the family `name` (label `label`)?"""
    name = name.casefold()
    return _belongs(folder.casefold(), name, (label or name).casefold(), _lines_for(name, alias_map), alias_map)


def match_all(folders: list[str], families: list[tuple[str, str]], alias_map: AliasMap) -> dict[str, list[str]]:
    """folder -> family names, for families given as (name, label); only folders that belong to at least one."""
    prepared = []
    for name, label in families:
        key = name.casefold()
        prepared.append((name, key, (label or name).casefold(), _lines_for(key, alias_map)))

    result = {}
    for folder in folders:
        lowered = folder.casefold()
        found = [name for name, key, label, lines in prepared if _belongs(lowered, key, label, lines, alias_map)]
        if found:
            result[folder] = found
    return result
