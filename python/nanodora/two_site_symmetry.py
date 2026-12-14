# SPDX-License-Identifier: Apache-2.0
"""Point groups of ideal three-point frames. No chemical species are inferred."""
import re
from unicodedata import normalize

from .organic_inference import _UNSAFE
from .symmetry_r6 import _GROUP


_REQUEST = re.compile(
    r"(?:^|[.?!] )(?:what is|find|determine|identify) (?:the )?(?:molecular )?"
    r"(?:point|symmetry) group of ([^.?!]+)[?.]?$"
)
_FRAME = re.compile(
    r"(?:(?:a|an|the) )?(bent|angular|linear) (ax2|ab2|axy|abc)(?: molecule| frame)?"
)
# Only bind the multiplicity of an anonymous input to the requested label.
# Two equivalents alone establish neither incorporation nor a bond angle.
_PAIR = re.compile(
    r"\b([a-z]) (?:reacts|combines) with (?:2|two) equivalents of "
    r"(?:(?:gas|solid|liquid|unit|component) )?([a-z])\b,? "
    r"(?:it )?(?:forms?|gives?|produces?|forming|giving|producing|to form) "
    r"(?:the )?(?:[a-z]+ ){0,3}(?:product|compound|adduct) ([a-z])(?=[.,; ]|$)"
)
_CONFLICT = re.compile(
    r"\b(?:not|except|never|no|without|excess|mixture|isomers?|conform\w*|chiral|"
    r"asymmetr\w*|inequivalent|unequal|different arms|distort\w*|twist\w*|"
    r"tetrahedral|square|octahedral|pyramidal|angles?|degrees?|ring|bridged)\b|°"
)


def _model(q):
    ask = _REQUEST.search(q)
    if not ask or _CONFLICT.search(q):
        return None
    target = ask[1]
    if direct := _FRAME.fullmatch(target):
        if ask.start() != 0:
            return None
        return direct[1] == "linear", direct[2].endswith("2"), (
            "use the stated three-point geometry and endpoint labels",
        )
    label = re.fullmatch(r"(?:(?:product|compound|adduct) )?([a-z])", target)
    if not label:
        return None
    context = q[:ask.start()]
    pairs = [m for m in _PAIR.finditer(context) if m[3] == label[1]]
    if len(pairs) != 1 or len(set(pairs[0].groups())) != 3:
        return None
    if len(re.findall(rf"\b(?:product|compound|adduct) {label[1]}\b", context)) != 1:
        return None
    shapes = re.findall(r"\b(linear|bent|angular)\b", context)
    if len(shapes) > 1 or (shapes and shapes[0] not in pairs[0][0].split()):
        return None
    return shapes == ["linear"], True, (
        "conditional model: assume each of two identical units contributes one equivalent point",
        "use the stated shape" if shapes else
        "use a generic non-collinear angle; a straight angle would give D-infinity-h",
        "multiplicity alone cannot determine geometry, incorporation or actual molecular symmetry",
    )


def find_two_site_symmetry(question, choices):
    if not isinstance(question, str) or len(question) > 1600 or _UNSAFE.search(question):
        return ()
    if not 2 <= len(choices) <= 8 or not all(isinstance(c, str) and 0 < len(c) <= 24 for c in choices):
        return ()
    groups = tuple(re.sub(r"[\s_{}$]", "", normalize("NFKC", c).casefold()) for c in choices)
    if len(set(groups)) != len(groups) or not all(
        _GROUP.fullmatch(g) or g in ("d∞h", "c∞v") for g in groups
    ):
        return ()
    model = _model(" ".join(normalize("NFKC", question).casefold().split()))
    if model is None:
        return ()
    linear, equivalent, trace = model
    if linear:
        group = "d∞h" if equivalent else "c∞v"
        reason = "continuous axial rotations; endpoint exchange " + ("allowed" if equivalent else "broken")
    elif equivalent:
        group = "c2v"
        reason = "the frame plane and bisecting mirror give two vertical mirrors and a twofold rotation"
    else:
        group = "cs"
        reason = "only the frame plane is preserved when the two endpoints are distinct"
    if group not in groups:
        return ()
    return ((groups.index(group), "ideal_two_site_point_group", group, None, trace + (
        reason, "https://web.mit.edu/5.03/www/readings/point_groups/point_groups.pdf",
    )),)
