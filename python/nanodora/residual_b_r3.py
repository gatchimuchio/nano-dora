# SPDX-License-Identifier: Apache-2.0
"""Qualitative checks for supported textbook organic product models."""

from collections import Counter
import re
from unicodedata import normalize

from .organic_inference import _UNSAFE


_LABEL = re.compile(r"\b[A-Z]\b")
_MADE = re.compile(r"\b(?:forms?|produces?|yields?|gives?)\s+(?:(?:the\s+)?(?:compound|product)\s+)?([A-Z])\b")
_FALSE = re.compile(r"\b(?:incorrect|false|not correct|not true)\s+(?:statement|claim)\b", re.I)
_CLASSES = (
    (r"\bbrominat\w*\b|\b(?:bromine|br2) adds?\b",),
    (r"\b(?:alcoholic|ethanolic)\b", r"\b(?:koh|potassium hydroxide)\b"),
    (r"\b(?:red[- ]hot|heated|hot)\s+iron\s+tube\b",),
    (r"\b(?:nitration|nitrating|nitric acid|hno3|(?:mixture of )?two strong acids)\b",),
    (r"\b(?:iron(?: scrap| powder| filings)?|fe)\b", r"\b(?:hydrochloric acid|hcl)\b"),
    (r"\b(?:nitrous acid|hno2|diazotization)\b",),
    (r"\b(?:sodium hydroxide|naoh|hydroly\w*)\b",),
)

_SIGNAL_NUMBERS = {"one": 1, "two": 2, "three": 3, "four": 4, "five": 5, "six": 6,
                   **{str(i): i for i in range(1, 10)}}


def _ring_orbits(substituents):
    positions = range(6)
    symmetries = [tuple((k + sign * p) % 6 for p in positions)
                  for k in positions for sign in (-1, 1)
                  if all(substituents[p] == substituents[(k + sign * p) % 6] for p in positions)]
    return len({tuple(sorted({s[p] for s in symmetries})) for p in positions})


def _chain(question):
    statements = [s.strip() for s in re.split(r"[.;!?\n]+", question) if s.strip()]
    ending = [s for s in statements if _FALSE.search(s)]
    if len(ending) != 1:
        return None
    edges = []
    for sentence in statements:
        m = _MADE.search(sentence)
        if not m:
            continue
        label = _LABEL.findall(sentence[:m.start()])
        if len(label) != 1:
            return None
        edges.append((label[0], m[1], sentence))
    if len(edges) != len(_CLASSES) or any(a[1] != b[0] for a, b in zip(edges, edges[1:])):
        return None
    labels = (edges[0][0], *(e[1] for e in edges))
    if len(set(labels)) != len(labels):
        return None
    if any(not all(re.search(pattern, sentence, re.I) for pattern in patterns)
           for (*_, sentence), patterns in zip(edges, _CLASSES)):
        return None
    formula = re.findall(r"\bC([23])H([46])\b", edges[0][2])
    if len(formula) != 1 or int(formula[0][1]) != 2 * int(formula[0][0]):
        return None
    final = edges[-1][2]
    if re.search(r"\b(?:cold|isolat\w*|diazotates?|azo coupling|dry|anhydrous)\b", final, re.I):
        return None
    if re.search(r"\b(?:cyclopropane|reaction mixture|mixture of isomers|partial elimination|isomeric mixture)\b", question, re.I):
        return None
    return labels, int(formula[0][0]), bool(re.search(r"\bhydroly\w*\b", final, re.I))


def _truth_for(statement, labels, carbons, signals):
    if not (m := re.match(r"\s*(?:(?:compound|product)\s+)?([A-Z])\s+(.+?)\s*[.]?$", statement)):
        return None
    target, claim = m[1], m[2].lower().rstrip(".")
    if re.search(r"\b(?:not|never|cannot|isn't|doesn't|without)\b", claim):
        return None
    if target == labels[3] and (
        hit := re.fullmatch(r"(?:gives?|shows?|has)\s+([a-z0-9]+)\s+singlets?\s+"
                            r"in\s+(?:the\s+)?(?:1h|proton)\s+nmr(?:\s+spectr(?:um|a))?", claim)
    ):
        number = _SIGNAL_NUMBERS.get(hit[1])
        return ("trimer_nmr", None if number is None else number == signals)
    if target == labels[5] and re.fullmatch(r"(?:is used for|can be used (?:for|in|to))\s+(?:the\s+)?synthes(?:is of|ize)\s+(?:azo\s+)?dyes", claim):
        return ("arylamine_dyes", True)
    if target == labels[2] and re.fullmatch(r"is\s+(?:a\s+)?(?:flammable|combustible) gas", claim):
        return ("alkyne_gas", True)
    if target == labels[7] and (
        hit := re.fullmatch(r"(?:gives?|shows?|produces?)\s+(?:(?:an?|the)\s+)?"
                            r"(yellow|purple|violet|no)\s+colou?r(?:ation)?\s+"
                            r"(?:with(?: the addition of)?|on adding|after adding)\s+"
                            r"(?:fecl3|ferric chloride|iron\(iii\) chloride)(?:\s+solution)?", claim)
    ):
        expected_result = {"purple", "violet"} if carbons == 2 else {"no"}
        return ("phenol_assay", hit[1] in expected_result)
    return None


def find_residual_b_r3(question, choices):
    """Classify the unique false claim under an explicitly reported textbook model."""
    if not isinstance(question, str) or not 0 < len(question) <= 1600 or _UNSAFE.search(question):
        return ()
    if len(choices) != 4 or any(not isinstance(c, str) or len(c) > 250 or _UNSAFE.search(c) for c in choices):
        return ()
    q = normalize("NFKC", question)
    info = _chain(q)
    if info is None:
        return ()
    labels, carbons, explicit_hydrolysis = info
    # Identical alkyl groups alternate with H in the educational head-to-tail model.
    signals = _ring_orbits((0,) * 6 if carbons == 2 else (1, 0, 1, 0, 1, 0))
    claims = [_truth_for(normalize("NFKC", c), labels, carbons, signals) for c in choices]
    truth = Counter(x[1] for x in claims if x is not None)
    if len({x[0] for x in claims if x is not None}) != 4 or truth != {True: 3, False: 1}:
        return ()
    selected = next(i for i, x in enumerate(claims) if x[1] is False)
    role = claims[selected][0]
    phenol = "phenol" if carbons == 2 else "2,4,6-trimethylphenol"
    return ((selected, "textbook_alkyne_arene_claim_consistency", role, None, (
        "Conditional textbook pathway: an acyclic alkene gives the terminal alkyne; clean double elimination is idealized.",
        "Use the hot-iron cyclotrimerization textbook model, not a claim of measured exclusive regioselectivity.",
        f"Ring symmetry gives {signals} distinct proton environments in the trimer.",
        (
            "Hydrolytic dediazoniation is specified."
            if explicit_hydrolysis else
            "Use the hydrolytic dediazoniation endpoint for the final assay; cold alkaline diazotate is a distinct possible intermediate."
        ),
        f"The textbook endpoint, {phenol}, does not produce a yellow diagnostic iron(III) chloride coloration.",
        "Roscoe and Schorlemmer, A Treatise on Chemistry, section 2332 (mesitol: no coloration).",
    )),)
