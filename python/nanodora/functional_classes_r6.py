# SPDX-License-Identifier: Apache-2.0
"""Formal functional-group and acid-strength comparisons on paired written equations."""

import re
from unicodedata import normalize
from .organic_inference import _UNSAFE

# Qualitative classes, not a choice of lab conditions, amount or order.
_ACID = {
    "h3o+": "strong", "hcl": "strong", "h2so4": "strong", "hbr": "strong",
    "ch3cooh": "weak", "hcooh": "weak", "c2h5cooh": "weak",
    "nahso3": "weak", "khso3": "weak", "nh4cl": "weak",
}
_TERM = r"[\w\-(),\[\]]{1,128}"


def _normalize(text):
    return " ".join(normalize("NFKC",text).casefold().replace("→","->").split())


def _classes(line):
    # Identify a carbonyl addition where the anionic nucleophile competes
    # for protons, or an aqueous hydrolysis retaining the carbon skeleton.
    match = re.fullmatch(rf"({_TERM})\s*\+\s*(?:na|k)cn\s*\+\s*([a-z])\s*-+>\s*({_TERM})",line)
    if match and re.search(r"(?:one|al)$",match[1]) and "hydroxy" in match[3] and match[3].endswith("nitrile"):
        return match[2],"weak"
    match = re.fullmatch(rf"({_TERM})nitrile\s*\+\s*([a-z])\s*\(h2o\)\s*-+>\s*({_TERM})oic acid",line)
    if match and match[1].removesuffix("e") == match[3]:
        return match[2],"strong"


def find_functional_classes_r6(question,choices):
    if not isinstance(question,str) or len(question)>900 or not 2<=len(choices)<=8:
        return ()
    if not all(isinstance(c,str) and 0<len(c)<80 for c in choices):
        return ()
    if any(_UNSAFE.search(x) for x in (question,*choices)):
        return ()
    lines = [_normalize(s) for s in question.splitlines() if s.strip()]
    if len(lines)!=3 or not re.fullmatch(
            r"(?:choose|select|identify) (?:the )?(?:suitable |appropriate )?reagents? "
            r"for (?:the )?(?:following )?(?:mentioned )?(?:reactions|equations)[:.]*",lines[0]):
        return ()
    pairs = tuple(map(_classes,lines[1:]))
    if not all(pairs) or len(dict(pairs)) != 2:
        return ()
    required = dict(pairs)
    hits=[]
    for i,c in enumerate(choices):
        matches=[re.fullmatch(r"([a-z])\s*=\s*([a-z0-9+]+)",p.strip()) for p in re.split("[,;]",_normalize(c))]
        if len(matches)!=2 or not all(matches):
            return ()
        categories={m[1]:_ACID.get(m[2]) for m in matches}
        if categories.keys()!=required.keys() or None in categories.values():
            return ()
        if categories==required:
            hits.append(i)
    if len(hits)!=1:
        return ()
    return ((hits[0],"formal_acidity_and_functional_class_comparison","relative acid strength",None,(
        "classify written functional group changes independently of label order",
        "compare proton competition in anionic addition with activation in hydrolysis",
        "textbook acid-class model only, no operational conditions or safety assessment",
        "https://openstax.org/books/organic-chemistry/pages/20-7-chemistry-of-nitriles",
    )),)
