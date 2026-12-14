# SPDX-License-Identifier: Apache-2.0
"""Compare stated arene paths by constitutional reachability, not yield.

Model disagreements as branching sites.  A branch may subsequently lose a
substituent, so a contested intermediate need not imply a different final
connectivity.  Require the sole reachable choice to survive two alternative
directing conventions for a free amino group.
"""

import re
from unicodedata import normalize

from .aromatic_constraints6 import (
    _ALL_EMPTY, _ELECTROPHILES, _META, _ORTHO_PARA, _ring_distance,
    _rings_match, _stages, _transitions,
)
from .organic_inference import _UNSAFE


def _ketone_ring(text):
    """Read mono- and disubstituted acetophenone locants in either direction."""
    m = re.fullmatch(
        r"(?:which|identify|select|choose) (?:the )?(?:sequence|route)\b"
        r"[^.?]{0,110}\b(?:of|to|for) (.+?),? (?:beginning with|starting from) benzene[?.]?", text
    )
    if not m or re.search(r"\b(?:not|cannot|least|except|impossible|incorrect|avoid|fails?)\b", text):
        return None
    name = m[1]
    if name.startswith("1-(") and name.endswith("phenyl)ethan-1-one"):
        prefix = name[3:-len("phenyl)ethan-1-one")]
    elif name.endswith("acetophenone"):
        prefix = name[:-len("acetophenone")]
    else:
        return None
    field = r"([2-6])-(bromo|amino|nitro|ethoxy|hydroxy)"
    if not re.fullmatch(rf"{field}(?:-{field})?", prefix):
        return None
    ring = list(_ALL_EMPTY)
    ring[0] = "acetyl"
    for locant, group in re.findall(field, prefix):
        site = int(locant) - 1
        if ring[site] is not None or group in ring:
            return None
        ring[site] = group
    return tuple(ring)


def _next_rings(ring, op, protonated):
    if not (protonated and "amino" in ring and _ELECTROPHILES.get(op) == "nitro"):
        for product, _ in _transitions(ring, op):
            yield product
        return
    if "nitro" in ring:
        return
    # Strong acid can change an amino director to an anilinium director.
    # The protonation convention is local to this comparison.  It does not
    # replace the underlying substituent in the next constitutional state.
    directors = [(i, group) for i, group in enumerate(ring) if group is not None]
    vacant = {i for i, group in enumerate(ring) if group is None}
    preferred = []
    for site, group in directors:
        if group == "amino" or group in _META:
            distances = (2,)
        elif group in _ORTHO_PARA:
            distances = (1, 3)
        else:
            return
        preferred.append({s for s in vacant if _ring_distance(s, site) in distances})
    # As in the base solver, use a shared site if one exists, otherwise
    # enumerate sites with some support without predicting their proportions.
    for s in sorted(set.intersection(*preferred) or set.union(*preferred)):
        yield ring[:s] + ("nitro",) + ring[s + 1:]


def _reachable(operations, target, protonated):
    states = {_ALL_EMPTY}
    for operation in operations:
        states = {new for old in states for new in _next_rings(old, operation, protonated)}
        if not states:
            return False
    return any(_rings_match(state, target) for state in states)


def _temporary_director(paths, target):
    """A formal ring-locant model for a removable, activating director.

    A full alternating substitution pattern leaves one shared vacant ortho/
    para director site.  Require the directing group to predate all three
    substituents and to be removed without disturbing the installed groups.
    No assertion of chemical compatibility of a free amine is made.
    """
    occupied = {i for i,group in enumerate(target) if group}
    if len(occupied) != 3 or any((i+2)%6 not in occupied for i in occupied):
        return ()
    candidates = []
    for i, path in enumerate(paths):
        # Track every step symbolically, including any removed group.
        states = {(_ALL_EMPTY, False)}
        for op in path:
            output = set()
            for ring, started in states:
                if op not in _ELECTROPHILES:
                    for next_ring,_ in _transitions(ring,op):
                        begins = next_ring.count("amino") == 1 and next_ring.count(None) == 5
                        if "amino" in ring and ring.count(None) != 2:
                            continue
                        output.add((next_ring,started or begins))
                elif not started:
                    if op == "hno3/h2so4" and ring == _ALL_EMPTY:
                        output.update((state,False) for state,_ in _transitions(ring,op))
                elif "amino" in ring:
                    group = _ELECTROPHILES[op]
                    if group not in target or group in ring:
                        continue
                    d = ring.index("amino")
                    for pos,prev in enumerate(ring):
                        if prev is None and _ring_distance(d,pos) in (1,3):
                            output.add((ring[:pos]+(group,)+ring[pos+1:],True))
            states = output
        if any(active and _rings_match(ring,target) for ring,active in states):
            candidates.append(i)
    return candidates


def find_arene_r6(question, choices):
    """Return a unique, model-conditional connectivity match or abstain."""
    if not isinstance(question, str) or not 2 <= len(choices) <= 6 or len(question) > 420:
        return ()
    if any(not isinstance(c, str) or not 0 < len(c) <= 480 for c in choices):
        return ()
    q = " ".join(normalize("NFKC", question).casefold().split())
    if _UNSAFE.search(q) or any(_UNSAFE.search(c) for c in choices):
        return ()
    target = _ketone_ring(q)
    if target is None:
        return ()
    paths = tuple(map(_stages, choices))
    if not all(paths):
        return ()
    if "high-yield" in q:
        guided = _temporary_director(paths, target)
        if len(guided) == 1:
            return ((guided[0], "formal_removable_director_pattern", "alternating substitution", None, (
                "rank paths with one common directing site across all installations",
                "three positions ortho or para to one temporary site are pairwise meta",
                "idealized locant model assumes the activating group remains ortho/para directing",
                "free amine coordination and protonation invalidate a literal yield prediction",
                "this is a positional proxy and provides no evidence of actual high yield",
            )),)
    matches = [
        tuple(i for i, path in enumerate(paths) if _reachable(path, target, protonated))
        for protonated in (False, True)
    ]
    if len(matches[0]) != 1 or matches[0] != matches[1]:
        return ()
    return ((matches[0][0], "conditional_arene_connectivity_across_director_models",
             "unique reachable ring pattern under both models", None, (
                 "apply functional-group compatibility and enumerate competing directors",
                 "compare final substituent positions modulo ring rotations and reflection",
                 "same unique path under free-amine and anilinium directing conventions",
                 "conditional connectivity only; selectivity, side reactions and yield remain unresolved",
             )),)
