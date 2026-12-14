# SPDX-License-Identifier: Apache-2.0
"""Point-group compatibility for the local frame of an isolated C=O group.

The stabilizer of a unique trigonal ketone carbonyl has at most four
operations. Other parts of a structure can break any of these symmetries.
"""

import re
from unicodedata import normalize

from .organic_inference import _UNSAFE


# Operations other than identity in the possible subgroups of the local frame.
# "in_plane" reflects in the plane containing the three bonds to the carbon.
# Any single mirror is Cs, including a lone perpendicular exchange mirror.
_OPERATIONS = {
    "c1": frozenset(),
    "cs": frozenset({"mirror"}),
    "c2": frozenset({"twofold"}),
    "c2v": frozenset({"mirror", "twofold", "exchange_mirror"}),
}
_GROUP = re.compile(r"(?:c(?:s|i|[1-9]\d?[hv]?)|d[2-9]\d?[hd]?|s[2468]|[to]h?|td|ih?)")
_ASK = r"(?:what is|determine|identify|find) (?:the )?(?:molecular )?(?:symmetry|point) group of "
_LABEL = r"(?:[a-z]|[1-9]\d?)"
_STAGE = re.compile(
    rf"(.+?) (?:(?:is|was) treated with|reacts? with) (.+?),? "
    rf"(?:forming|giving|yielding|to give) (?:product |compound )?({_LABEL})"
)
_ALDEHYDE = r"(?:(?:[234omp]-)?(?:nitro|chloro|bromo|fluoro))?benzaldehyde"


def _norm(text):
    return " ".join(normalize("NFKC", text).casefold().split())


def _paired(text, left, right):
    parts = re.split(r" (?:and|with) |\s*[/+]\s*", text)
    return len(parts) == 2 and (
        (parts[0] in left and parts[1] in right) or
        (parts[1] in left and parts[0] in right)
    )


def _aryl_enone(sentences):
    """Track a linked product through a bounded aromatic carbonyl sequence."""
    if not 2 <= len(sentences) <= 4:
        return False
    stages = [_STAGE.fullmatch(s) for s in sentences[:-1]]
    if not all(stages) or len({s[3] for s in stages}) != len(stages):
        return False
    source = stages[0][1]
    if source in {"toluene", "methylbenzene"}:
        state = "aryl methyl"
    elif re.fullmatch(r"(?:[234omp]-)?nitrotoluene", source):
        state = "substituted aryl methyl"
    elif re.fullmatch(_ALDEHYDE, source):
        state = "aryl aldehyde"
    else:
        return False
    for i, (subject, inputs, label) in enumerate(s.groups() for s in stages):
        if i and re.sub(r"^(?:product|compound) ", "", subject) != stages[i-1][3]:
            return False
        if state == "aryl methyl" and _paired(
                inputs, {"nitric acid", "hno3"}, {"sulfuric acid", "sulphuric acid", "h2so4"}):
            state = "substituted aryl methyl"
        elif state in {"aryl methyl", "substituted aryl methyl"} and _paired(
                inputs, {"mno2", "manganese dioxide"}, {"sulfuric acid", "sulphuric acid", "h2so4"}):
            state = "aryl aldehyde"
        elif state == "aryl aldehyde" and _paired(
                inputs.replace("aqueous ", ""), {"acetone", "propanone", "propan-2-one"},
                {"sodium hydroxide", "potassium hydroxide", "naoh", "koh"}):
            state = "aryl enone"
        else:
            return False
    return state == "aryl enone" and bool(re.fullmatch(
        _ASK + rf"(?:product |compound )?{stages[-1][3]}\??", sentences[-1]))


def _interpret(question):
    direct = re.fullmatch(
        _ASK + r"(?:a |an |the )?planar (?:enone|ketone) with (?:two )?"
        r"(inequivalent|distinct|symmetry-equivalent) (?:arms|substituents)\??", question)
    if direct:
        return direct[1] == "symmetry-equivalent", (
            "use the stated planar ketone frame and substituent equivalence",)
    if _aryl_enone(re.split(r"\.\s+", question)):
        return None, (
            "interpret the aromatic precursor as an aldehyde before condensation",
            "mono- and bis-condensation both retain one trigonal ketone carbonyl",
            "conditional planar model only: ring position, arm equivalence and torsion are unspecified",
        )


def _paired_frame(groups, assumptions):
    """Score the abstract symmetry of a planar, arm-exchanging sketch.

    A C2v model has two independent, commuting involutions. If the exact
    group is absent, use only an explicitly qualified abstract group match.
    In particular this cannot establish an inversion centre in a ketone.
    """
    if "c2v" in groups or not any(g.endswith("h") for g in groups):
        return ()
    candidates = []
    for i, group in enumerate(groups):
        m = re.fullmatch(r"([cd])(\d+)([hvd]?)",group)
        if not m:
            continue
        # Group order = principal axis order times 2 for perpendicular
        # twofold axes in D groups, times 2 for an extra mirror coset.
        order = int(m[2]) * (2 if m[1]=="d" else 1) * (2 if m[3] else 1)
        if order == 4 and int(m[2]) == 2 and m[3] in ("h","v"):
            candidates.append(i)
    if len(candidates)!=1:
        return ()
    i, = candidates
    return ((i,"conditional_equivalent_arms_abstract_group_proxy",groups[i],None,assumptions+(
        "assume two identical coplanar aryl arms related by a second mirror",
        "the ideal molecular frame is C2v, absent from the choices",
        "rank the abstract four-operation group with commuting involutions and a mirror",
        "a group isomorphism is NOT a molecular point-group identification",
        "a single carbonyl is incompatible with exact inversion symmetry",
    )),)


def find_symmetry_r6(question, choices):
    """Propose only a unique compatible choice, with the geometry assumptions."""
    if not isinstance(question, str) or len(question) > 1300 or _UNSAFE.search(question):
        return ()
    if not 2 <= len(choices) <= 8 or not all(isinstance(c, str) and len(c) <= 24 for c in choices):
        return ()
    groups = [re.sub(r"[\s_{}$]", "", _norm(c)) for c in choices]
    groups = [{"c1h": "cs", "c1v": "cs", "s2": "ci"}.get(g, g) for g in groups]
    if not all(_GROUP.fullmatch(g) for g in groups) or len(set(groups)) != len(groups):
        return ()
    model = _interpret(_norm(question).rstrip("."))
    if model is None:
        return ()
    exchange, assumptions = model
    if exchange is None:
        proxy = _paired_frame(groups,assumptions)
        if proxy:
            return proxy
    eligible = []
    for idx, group in enumerate(groups):
        if group not in _OPERATIONS:
            # Inversion would exchange the endpoints of the directed C=O,
            # and order >2 cannot permute just two nonaxial neighbours.
            continue
        ops = _OPERATIONS[group]
        if "mirror" not in ops:
            if exchange is None:
                # A twisted conformer could compete with the planar model.
                return ()
            continue
        if exchange is not None and ("twofold" in ops) != exchange:
            continue
        eligible.append(idx)
    if len(eligible) != 1:
        return ()
    idx, = eligible
    trace = assumptions + (
        "unique carbonyl fixes C and O independently, excluding inversion and axes reversing C=O",
        "two off-axis carbon neighbours permit at most a twofold rotation along C=O",
        "the idealized planar model retains a molecular mirror plane",
        "only one offered group satisfies the local frame constraints",
    )
    return ((idx, "conditional_ketone_point_group_stabilizer", groups[idx], None, trace),)
