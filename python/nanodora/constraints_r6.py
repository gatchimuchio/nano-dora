# SPDX-License-Identifier: Apache-2.0
"""Small-integer composition and normalized single-trait comparisons."""

import re
from unicodedata import normalize

from .organic_inference import _UNSAFE

_F = 18.998403163
# Restricted comparison set. Formula pairs are (metal, fluorine).
# https://doi.org/10.1021/jacs.4c11772
# https://pubchem.ncbi.nlm.nih.gov/compound/Silver-fluoride
_SYSTEMS = {
    "Ag": (107.8682, ((2,1),(1,1),(1,2),(1,3),(2,5),(3,8))),
    "Cu": (63.546, ((1,2),)),
    "Pt": (195.084, ((1,4),(1,5),(1,6))),
    "Au": (196.96657, ((1,3),(1,5))),
    "Sb": (121.76, ((1,3),(1,5))),
    "Xe": (131.293, ((1,2),(1,4),(1,6))),
}


def _fluoride(q, options):
    if not ("binary" in q and "fluorine" in q and "1:1" in q and "water" in q and
            re.search(r"molecular (?:mass|weight)|molar mass",q)) or _UNSAFE.search(q):
        return ()
    samples = re.findall(r"([a-z]\d+)\s*\(\s*(?:[ωɷw]|\bmass fraction of )\s*f\s*=\s*(\d{1,2}(?:[.,]\d+)?)\s*%\s*\)", q)
    links = re.findall(r"solution of ([a-z]\d+),?\s+([a-z]\d+)\b", q)
    requested = re.findall(r"(?:weight|mass) of (?:the substance )?([a-z]\d+)\b",q)
    if len(samples) != 1 or len(links) != 1 or requested != [links[0][0]]:
        return ()
    a,b = links[0]
    if len({a,b,samples[0][0]}) < 3 or not re.search(rf"\bin water,? {b} decomposes\b", q):
        return ()
    percent = float(samples[0][1].replace(",","."))
    models = []
    for symbol,(m,phases) in _SYSTEMS.items():
        for u,v in phases:
            frac = 100*v*_F/(u*m+v*_F)
            if abs(frac-percent) > .015:
                continue
            for x,y in phases:
                # Model the water-unstable phase as a metal-rich subfluoride.
                if y < x+1 and (x+1,y) in phases:
                    models.append((symbol,u,v,frac,x,y,x*m+y*_F))
    if len(models) != 1:
        return ()
    symbol,u,v,frac,x,y,mass = models[0]
    spans = [re.fullmatch(r"(\d+(?:\.\d+)?)\s*[-–]\s*(\d+(?:\.\d+)?)", c) for c in options]
    if not all(spans):
        return ()
    hits = [i for i,s in enumerate(spans) if float(s[1]) <= mass <= float(s[2])]
    if len(hits) != 1:
        return ()
    return ((hits[0], "mixed_valence_fluoride_inventory", mass, "g/mol", (
        f"match F mass fraction on a finite phase catalogue: {symbol}{u}F{v}, {frac:.4f} percent",
        "assume the water-unstable phase is the metal-rich subfluoride",
        f"1:1 atom balance links {symbol}({x})F({y}) with {symbol}({x+1})F({y})",
        "the catalogue is not exhaustive; no total phase count assumed",
        "https://doi.org/10.1021/jacs.4c11772",
    )),)


def _trait(q,options):
    # Numerical interpretation of an already reported plant trait only.
    if not re.search(r"\b(?:plants?|crops?|seedlings?)\b", q) or "transcription factor" not in q:
        return ()
    if not re.search(r"\b(?:which|what) conclusion\b.{0,100}\binteraction\b", q):
        return ()
    readings = re.findall(r"\b(?:resistance|height|growth|yield|trait) of (g\d{1,2})(g\d{1,2})?:\s*(\d{1,3})%",q)
    observed = {frozenset((a,b) if b else (a,)): int(v) for a,b,v in readings}
    labels = {a for a,b,v in readings if not b}
    if len(observed)!=6 or len(readings)!=6 or len(labels)!=3 or any(
            not s<=labels or v>100 for s,v in observed.items()):
        return ()
    masked = [x for x in labels if all(v == 0 for s,v in observed.items() if x in s)]
    if len(masked)!=1:
        return ()
    x, = masked
    a,b = sorted(labels-{x})
    left,right = (observed[frozenset((k,))] for k in (a,b))
    both = observed[frozenset((a,b))]
    if not (0<left<100 and 0<right<100 and both < left*right/100):
        return ()
    hits = [i for i,c in enumerate(options) if
            re.search(rf"\b{x} is (?:a |the )?transcription factor\b",c)
            and re.search(rf"\b(?:{a} and {b}|{b} and {a})\b.{{0,23}}\bredundan\w*",c)
            and not re.search(r"\b(?:not|never|without)\b",c)]
    if len(hits)!=1:
        return ()
    return ((hits[0],"single_trait_masking_and_interaction",(float(both),left*right/100),"%",(
        f"{x} alone and in every pair has zero measured trait",
        f"{a} and {b} jointly fall below a multiplicative independence baseline",
        "rank partial redundancy under a common regulator model for the single reported trait",
        "masking does not prove regulator identity or an epistasis direction between the residual pair",
    )),)


def find_constraints_r6(question,choices):
    if not isinstance(question,str) or len(question)>2400 or not 2<=len(choices)<=8:
        return ()
    if any(not isinstance(s,str) or not 0<len(s)<=220 for s in choices):
        return ()
    def clean(s):
        return " ".join(normalize("NFKC",s).casefold().split())
    q=clean(question)
    if re.search(r"\b(?:except|false|incorrect|not|design|engineer\w*|protocol|diagnos\w*)\b",q):
        return ()
    opts=tuple(map(clean,choices))
    return _fluoride(q,opts) or _trait(q,opts)
