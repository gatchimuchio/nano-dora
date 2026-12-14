# SPDX-License-Identifier: Apache-2.0
"""Reusable spin compatibility and ground-optical redshift rules."""

import re
from unicodedata import normalize


_REAL = r"(?:[0-9]{1,7}(?:\.[0-9]{1,9})?|\.[0-9]{1,9})"
_WUNIT = r"(?:å|angstroms?|nm|nanomet(?:er|re)s?|[µμu]m|micromet(?:er|re)s?)"
_WL = rf"(?P<num>{_REAL})\s*(?P<unit>{_WUNIT})(?![a-z])"
_LINE = r"(?:ly(?:man)?\s*[- ]?\s*(?:alpha|α)|lyα)"
_BAD = re.compile(r"\b(?:weapon\w*|explosiv\w*|warhead\w*|targeting|munition\w*)\b")
_ROWS = {
    "x": (("0", "1"), ("1", "0")),
    "y": (("0", "-i"), ("i", "0")),
    "z": (("1", "0"), ("0", "-1")),
}


def _text(s):
    s = normalize("NFKC", s).casefold().replace("−", "-").replace("–", "-").replace("—", "-")
    return " ".join(s.replace("$", "").replace("{", "").replace("}", "").split())


def _angstrom(match):
    value = float(match["num"])
    unit = match["unit"]
    if unit.startswith(("n", "nanomet")):
        return value * 10
    if unit.endswith("m") and unit[0] in "µμu" or unit.startswith("micromet"):
        return value * 10000
    return value


def _optical_redshift(question, choices):
    if not (re.search(r"\b(?:ground|earth)[ -]based\b", question, re.I)
            and re.search(r"\boptical\b", question, re.I)
            and re.search(r"\b(?:absorb\w*|absorption)\b", question, re.I)
            and re.search(r"\b(?:minimum|minimal|lowest|lower\s+(?:limit|bound)|at least)\b[^?.]{0,65}\bredshift\b|\bredshift\b[^?.]{0,28}\blower bound\b", question, re.I)
            and not re.search(r"\b(?:upper limit|maximum redshift|infrared telescope|space[ -]based|peculiar velocity)\b", question, re.I)):
        return ()
    rests = list(re.finditer(rf"(?:\b{_LINE}\b(?:\s+(?:line|wavelength|transition|resonance)){{0,2}}|\brest(?:[ -]frame)?\s+wavelength\b)\s*(?:(?:of|is|equals|at|about|near|approximately)\s+|[~≈=:]\s*)*{_WL}", question))
    if (not re.search(_LINE, question)
            or not re.search(r"\b(?:neutral hydrogen|hydrogen absorption|h\s*i|lyman[- ]alpha forest|quasars?)\b", question)
            or len({_angstrom(m) for m in rests}) != 1):
        return ()
    rest = _angstrom(rests[0])
    # The quoted rest line must actually be compatible with Ly alpha.
    if not 1200 <= rest <= 1230:
        return ()
    explicit = list(re.finditer(
        rf"\b(?:blue (?:edge|limit|cutoff)|(?:shortest|minimum) (?:detectable |observed |observable )?wavelength|"
        rf"(?:observed |optical |atmospheric )?wavelength cutoff|(?:sensitive|sensitivity|detect\w*|operat\w*)\s+(?:from|starts? at)|"
        rf"detect\w* only wavelengths (?:from|above|longer than)|observ\w* only at wavelengths (?:above|longer than))\s*"
        rf"(?:(?:of|is|equals|at|about|approximately|starts at|above)\s+|[~≈=:]\s*)*{_WL}", question))
    traces = [f"rest_wavelength={rest:g} angstrom", "observed_wavelength=(1+z)*rest_wavelength"]
    if explicit:
        if len({_angstrom(m) for m in explicit}) != 1:
            return ()
        floor = _angstrom(explicit[0])
        if not 2600 <= floor <= 8000:
            return ()
        traces.append(f"specified_observed_cutoff={floor:g} angstrom")
    else:
        if re.search(r"\b(?:cutoff|bandpass|blue edge|uves|spectrograph named|from \d[^.!?]{0,20}to \d)\b", question):
            return ()  # Named or specified instrumentation should not default silently.
        floor = 3500.0
        traces.extend((
            "ordinary ground-optical spectroscopy approximation: usable blue edge near 3500 angstrom, not a universal atmospheric cutoff",
            "observational scale: https://pure.port.ac.uk/ws/portalfiles/portal/53405055/Thesis_FINAL.pdf#page=71",
        ))
    z = floor/rest - 1.0
    opts = []
    for i, c in enumerate(choices):
        match = re.fullmatch(rf"(?:z\s*=\s*)?(?:(?:about|roughly|approximately)\s+|[~≈]\s*)?({_REAL})[.]?", c)
        if not match:
            return ()
        opts.append((abs(float(match[1])-z), i, float(match[1])))
    opts.sort()
    if (not opts or opts[0][0] > max(.12, z*.08)
            or len(opts) > 1 and opts[1][0] - opts[0][0] < .035):
        return ()
    _, i, _ = opts[0]
    return ((i, "ground_optical_lyalpha_redshift_limit", z, None, tuple(traces)),)


def _known_pauli(question, axis):
    found = []
    for first_or_second in ("first", "second"):
        m = re.search(rf"\b(?:the )?{first_or_second} row[^()\[\].;]{{0,72}}[([]\s*([+-]?[01i])\s*(?:,|\s)\s*([+-]?[01i])\s*[)\]]", question)
        if m is None:
            found.append(None)
        else:
            found.append(tuple("i" if x == "+i" else ("1" if x == "+1" else x) for x in m.groups()))
    if any(x is not None for x in found):
        return tuple(found) == _ROWS[axis]
    matrices = re.findall(r"\b(?:σ|sigma)\s*[_-]?\s*([xyz])\b", question)
    return bool(re.search(r"\bpauli\b", question) and set(matrices) == {axis})


def _spin_compatibility(question, choices):
    if not (re.search(r"\b(?:intrinsic angular momentum|spin(?:[ -]1/2| one half| operator))\b", question)
            and re.search(r"\b(?:2\s*[x×]\s*2|half|1/2)\b", question)
            and re.search(r"\beigen(?:vector|function|state|value)s?\b", question)
            and re.search(r"\b(?:which|what)\b[^?.]{0,110}\b(?:correct|true)\b", question)
            and not re.search(r"\b(?:incorrect|false|least true|not correct|not true)\b", question)):
        return ()
    axes = set(re.findall(r"\b([xyz])\s*[- ]\s*component\b", question))
    if len(axes) != 1:
        return ()
    axis, = axes
    if not _known_pauli(question, axis):
        return ()
    sym = re.findall(rf"\b(?:matrix|operator)\s+([a-z])\s*[_-]?\s*{axis}\b", question)
    sym = set(sym) - {"σ"}
    base = next(iter(sym)) if len(sym) == 1 else None
    i_symbol = rf"\b{base}\s*[_-]?\s*{axis}\b" if base else r"(?!)"
    def has_axis(text, other):
        if re.search(rf"\b{other}\s*[- ]\s*component\b", text):
            return True
        return bool(base and re.search(rf"\b{base}\s*[_-]?\s*{other}\b", text))
    total = r"\b(?:(?:total(?: intrinsic)? angular momentum|spin)(?:\s+operator)?\s+squared|square of (?:the )?(?:total )?(?:angular momentum|spin))\b"
    if base:
        total += rf"|\b{base}\s*(?:\^\s*2|²)(?!\d)"
    hits = []
    for i, c in enumerate(choices):
        parts = re.split(r"\b(?:but|whereas|however|and)\s+(?:is |are |can be |can |would be )?(?:not|never)\b", c, maxsplit=1)
        if len(parts) != 2:
            continue
        positive, negative = parts
        if not (re.search(r"\beigen(?:vector|function|state)s?\b", positive)
                and not re.search(r"\b(?:not|never|cannot)\b", positive)
                and (has_axis(positive, axis) or re.search(i_symbol, positive))
                and re.search(total, positive)
                and any(has_axis(negative, other) for other in "xyz" if other != axis)
                and not has_axis(negative, axis)
                and not re.search(total, negative)):
            continue
        hits.append(i)
    if len(hits) != 1:
        return ()
    return ((hits[0], "spin_half_total_square_but_not_perpendicular_component",
             "J² is scalar; perpendicular Pauli components share no eigenvector", None, (
                 f"cartesian_component={axis}; Pauli_2x2_representation",
                 "fixed_spin_1/2 gives J^2=(3/4)*hbar^2 times the identity",
                 "distinct Pauli components anticommute and are invertible, hence no simultaneous eigenvector",
                 "reference: https://www.mit.edu/~ashrstnv/spin.html",
             )),)


def find_physics_fill_r5(q, choices):
    if not isinstance(q, str) or not 0 < len(q) <= 2200 or not 2 <= len(choices) <= 8:
        return ()
    if any(not isinstance(c, str) or not 0 < len(c) <= 800 for c in choices):
        return ()
    question = _text(q)
    opts = tuple(_text(c) for c in choices)
    if any(_BAD.search(x) for x in (question, *opts)):
        return ()
    return _spin_compatibility(question, opts) + _optical_redshift(question, opts)
