# SPDX-License-Identifier: Apache-2.0
"""Infer idealized threefold point groups from substituent orbits.

Rigid planar aromatics are treated as their ideal molecular graphs.
This does not estimate equilibrium torsions or resolve conformer populations.
"""

from collections import Counter
import re
from unicodedata import normalize


def _normal(text):
    return " ".join(normalize("NFKC", text).casefold().replace("′", "'").replace("’", "'").split())


def _planar_frame(width, sites):
    """Return a complete Schoenflies group for a three-sector decoration.

    Each site is an unordered block: e.g. an edge with a symmetric fused
    ring or a singleton with a halogen. Preserve blocks, not just their union.
    """
    period = 3 * width
    pattern = frozenset(sites)

    def preserves(offset, sign):
        return frozenset(frozenset((offset + sign * n) % period for n in site)
                         for site in pattern) == pattern

    if not preserves(width, 1):
        return None
    # A planar framework supplies sigma_h. A mirror of the perimeter
    # supplies a vertical plane, hence also a C2 axis perpendicular to C3.
    mirrors = sum(preserves(width - 1 + k * width, -1) for k in range(3))
    if mirrors not in (0, 3):
        return None
    return ("d3h" if mirrors else "c3h",
            f"perimeter={period}, one-third rotation preserved, vertical mirrors={mirrors}")


def _fused(name):
    match = re.fullmatch(
        r"(benzo|triphenyleno)\[([^\]]+)\]trifuran-((?:\d{1,2},){5}\d{1,2})-hexaone", name)
    if not match:
        return None
    width = 2 if match[1] == "benzo" else 4
    positions = tuple(map(int, match[3].split(",")))
    # Two equivalent outer carbonyls per anhydride edge.
    if positions != tuple(k * (width + 1) + n for k in range(3) for n in (1, 3)):
        return None
    edges = []
    for i, term in enumerate(match[2].split(":")):
        m = re.fullmatch(r"(\d{1,2}),(\d{1,2})-c('*)", term)
        if not m or len(m[3]) != i:
            return None
        a, b = sorted((int(m[1]) - 1, int(m[2]) - 1))
        if not (0 <= a < b < 3 * width and b == a + 1 and a // width == b // width):
            return None
        edges.append(frozenset((a, b)))
    if len(edges) != 3 or len(set().union(*edges)) != 6:
        return None
    return _planar_frame(width, edges)


def _classify(name):
    if name in {"quinuclidine", "1-azabicyclo[2.2.2]octane"}:
        return "c3v", "ideal untwisted cage: three equivalent bridges, unlike bridgeheads prohibit sigma_h"
    if re.fullmatch(r"tri(?:isopropyl|propan-2-yl|isobutyl|sec-butyl|ethyl|propyl) borate", name):
        return "flexible", "alkyl ester rotors: no unique ligand conformation specified"
    name = name.replace(" ", "")
    subs = re.fullmatch(r"((?:\d{1,2},){2,5}\d{1,2})-(tri|hexa)(?:fluoro|chloro|bromo)triphenylene", name)
    if subs:
        locants = [int(x) - 1 for x in subs[1].split(",")]
        count = 3 if subs[2] == "tri" else 6
        if len(set(locants)) == len(locants) == count and min(locants) >= 0 and max(locants) < 12:
            return _planar_frame(4, [frozenset((x,)) for x in locants])
        return None
    return _fused(name)


def find_pointgroup_r6(question, choices):
    """Rank exact group matches on ideal rigid scaffolds, not subgroups."""
    if not isinstance(question, str) or len(question) > 2600 or not 2 <= len(choices) <= 8:
        return ()
    if not all(isinstance(c, str) and 0 < len(c) <= 220 for c in choices):
        return ()
    lines = [_normal(line) for line in question.splitlines() if line.strip()]
    if not lines:
        return ()
    ask = re.fullmatch(
        r"which (?:of (?:these|the following) )?(?:molecules?|compounds?) "
        r"(?:has|exhibits?|belongs to) (?:the )?(?:point group )?"
        r"([cd])[_ ]?\{?3([vh])\}?(?: (?:symmetry|point group))?\??", lines[0])
    if not ask:
        return ()
    target = ask[1] + "3" + ask[2]
    names = tuple(map(_normal, choices))
    if len(set(names)) != len(names) or len(lines) > 1 and Counter(lines[1:]) != Counter(names):
        return ()
    frames = tuple(_classify(name) for name in names)
    if None in frames:
        return ()
    matches = [i for i, (group, _) in enumerate(frames) if group == target]
    if len(matches) != 1:
        return ()
    idx, = matches
    trace = (
        "conditional idealized rigid geometry: use the full point group, rather than any subgroup",
        "assume coplanar aromatic ring systems; do not infer experimental conformer populations",
        frames[idx][1],
    )
    if any(group == "flexible" for group, _ in frames):
        trace += ("prefer symmetry enforced by a rigid framework over an unspecified flexible conformer",)
    return ((idx, "ideal_threefold_framework_symmetry", target, None, trace),)
