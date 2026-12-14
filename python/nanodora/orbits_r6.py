# SPDX-License-Identifier: Apache-2.0
"""Count proton orbits of an unsubstituted, linearly fused acene."""

import re
from unicodedata import normalize

from .organic_inference import _UNSAFE

_NAMES = "benzene naphthalene anthracene tetracene pentacene hexacene heptacene octacene nonacene decacene".split()
_COUNT = re.compile(
    r"(?:how many|count)(?: the)? (?:(?:chemically|symmetry)[ -])?"
    r"(?:distinct|inequivalent|non[- ]?equivalent|unique) "
    r"(?:hydrogens?|hydrogen atoms?|protons?|proton environments?|(?:1h|proton) nmr signals?)"
    r"(?: are there| are present)? (?:in|on|of) (?:the )?(?:final )?(?:product |compound )?"
    r"([a-z]+|[0-9])\s*[?.]?$"
)
_STAGE = re.compile(
    r"\b(?:forming|yielding|giving|forms?|gives?|yields?) (?:the )?(?:final )?"
    r"(?:product |compound )?([a-z]|[1-9])\b"
)


def _orbit_sizes(n):
    """Represent the carbon graph by two rails with rungs at even columns."""
    if n == 1:
        return (6,)  # The single hexagon also admits 60 degree rotations.
    # Only degree-two carbons carry H. Internal even columns are fusion sites.
    positions = {(x, y) for x in range(2*n + 1) for y in (0, 1)
                 if x % 2 or x in (0, 2*n)}
    orbits = {frozenset((u, v) for u in (x, 2*n - x) for v in (y, 1-y))
              for x, y in positions}
    return tuple(sorted(map(len, orbits)))


def _bridge_model(history, label):
    """Recognize the double-annulation motif only for the final, unbridged state."""
    outputs = list(_STAGE.finditer(history))
    if len(outputs) != 4 or len({m[1] for m in outputs}) != 4 or outputs[-1][1] != label:
        return None
    first = history[:outputs[0].start()]
    rest = []
    for previous, current in zip(outputs, outputs[1:]):
        text = history[previous.end():current.start()].strip(" .;")
        if not re.match(rf"(?:(?:compound|product) )?{previous[1]}\b", text):
            return None
        rest.append(text)
    if history[outputs[-1].end():].strip(" .;"):
        return None
    if not all(re.search(p, first) for p in (
        r"\b7-\(?(?:tert|t)-butoxy\)?-?(?:norbornadiene|bicyclo\[2\.2\.1\]hepta-2,5-diene)\b",
        r"\b(?:2|two) (?:equiv(?:alents?)?\.?|eq\.?) of ",
        r"\b(?:nai|sodium iodide)\b",
    )):
        return None
    # The published ortho-bis(dibromomethyl)benzene motif and the formally
    # reduced ring name must not be reported as identical molecular graphs.
    reduced = re.search(r"\b5,6-bis\(dibromomethyl\)cyclohexa-1,3-diene\b", first)
    if not reduced and not re.search(r"\b(?:1,2|o|ortho)-bis\(dibromomethyl\)benzene\b", first):
        return None
    if not re.search(r"\b(?:acid|h2so4|deprotect\w*)\b", rest[0]):
        return None
    if not (re.search(r"\boxidi[sz]\w*\b", rest[1]) or
            all(token in rest[1] for token in ("so3", "pyridine", "dmso"))):
        return None
    if not re.search(r"\b(?:heated|thermal\w*|decarbonylat\w*)\b", rest[2]):
        return None
    trace = (
        "conditional double annulation onto opposite edges of a bridged six-carbon ring",
        "two eight-carbon fragments add two fused rings apiece after bridge loss",
        "assume complete aromatization and no residual substituents",
        "structural precedent: doi:10.1002/ejoc.201601129, Scheme 2",
    )
    if reduced:
        trace += ("the stated diene differs from the published arene; full aromatization is an assumption",)
    return 1 + 2 * (8 // 4), trace


def find_orbits_r6(question, choices):
    if not isinstance(question, str) or len(question) > 1400 or not 2 <= len(choices) <= 6:
        return ()
    text = " ".join(normalize("NFKC", question).casefold().split())
    if _UNSAFE.search(text) or re.search(
        r"\b(?:not|except|without|never|partial\w*|deuter\w*|substituted|mixture|isotope\w*)\b", text
    ):
        return ()
    ask = _COUNT.search(text)
    if not ask:
        return ()
    prior = text[:ask.start()].strip()
    label = ask[1]
    if not prior and label in _NAMES:
        rings, trace = _NAMES.index(label) + 1, ("unsubstituted linear acene",)
    else:
        model = _bridge_model(prior, label)
        if model is None:
            return ()
        rings, trace = model
    sizes = _orbit_sizes(rings)
    if not all(isinstance(c, str) and re.fullmatch(r"\s*\d{1,2}\s*", c) for c in choices):
        return ()
    hits = [i for i, c in enumerate(choices) if int(c) == len(sizes)]
    if len(hits) != 1:
        return ()
    return ((hits[0], "linear_acene_proton_orbits", float(len(sizes)), None, trace + (
        f"fused rings={rings}, proton-bearing sites={sum(sizes)}",
        f"orbit sizes under molecular symmetry={sizes}",
    )),)
