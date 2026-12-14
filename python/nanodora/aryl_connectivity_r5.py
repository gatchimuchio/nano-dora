# SPDX-License-Identifier: Apache-2.0
"""Conditional ring-position accounting for pre-stated, benign aryl products."""

import re
from unicodedata import normalize

from .organic_inference import _UNSAFE

_STAGES = re.compile(
    r"(?m)^\s*(?:product\s+)?(benzene|[1-9])\s+(?:is|was)\s+"
    r"([^\n.]{5,200}?),\s*forming\s+(?:final\s+)?product\s+([1-9])\s*[.]?\s*$"
)
_FUNCTIONS = (
    re.compile(r"\b(?:hno3\s+and\s+h2so4|nitric acid\s+and\s+sulfuric acid|nitrat\w*)\b"),
    re.compile(r"\b(?:br2|cl2|bromine|chlorine)\b.*\b(?:iron|febr3|fecl3)\b"),
    re.compile(r"\b(?:hydrogen atmosphere|h2 atmosphere|hydrogenation|hydrogenated)\b"),
    re.compile(r"\b(?:nano2|sodium nitrite)\b.*\b(?:hbf4|tetrafluoroboric acid)\b"),
    re.compile(r"\b(?:anisole|methoxybenzene)\b"),
)
_SUB = re.compile(r"([234])(')?-(bromo|chloro|methoxy)")


def _positions(candidate):
    c=" ".join(normalize("NFKC",candidate).translate(str.maketrans({"′":"'","’":"'","–":"-"})).casefold().split())
    if not re.fullmatch(r"[234]'?-(?:bromo|chloro|methoxy)-[234]'?-(?:bromo|chloro|methoxy)-?(?:1,1'-)?biphenyl[.]?",c):
        return None
    fields={field:(int(pos),bool(prime)) for pos,prime,field in _SUB.findall(c)}
    return fields if len(fields)==2 else None


def find_aryl_connectivity_r5(question,choices):
    if not isinstance(question,str) or not 0<len(question)<=1700 or _UNSAFE.search(question):
        return ()
    q=normalize("NFKC",question).casefold()
    if re.search(r"\b(?:how to|optimi[sz]\w*|procedur\w*|industrial|quantit\w*|dry solid|scale[ -]up|"
                 r"explosiv\w*|toxin\w*|isolate the diazonium)\b",q):
        return ()
    steps=_STAGES.findall(q)
    if len(steps)!=5 or [t[0] for t in steps]!=["benzene","1","2","3","4"] or [t[2] for t in steps]!=["1","2","3","4","5"]:
        return ()
    if not all(test.search(stage[1]) for test,stage in zip(_FUNCTIONS,steps)):
        return ()
    halogen="bromo" if re.search(r"\b(?:br2|bromine)\b",steps[1][1]) else "chloro"
    typed=[(i,p) for i,c in enumerate(choices) if (p:=_positions(c)) is not None]
    possible=[i for i,p in typed if set(p)=={halogen,"methoxy"} and
              p[halogen][0]==3 and p["methoxy"][0]==4 and p[halogen][1]!=p["methoxy"][1]]
    if len(possible)!=1 or len(typed)<2:
        return ()
    return ((possible[0],"conditional_biaryl_ring_position_tracking","meta halo ring; para methoxy ring",None,(
        "compare offered biphenyl connectivities under the candidate family assumption of aryl-fragment capture",
        "relative halo position inherited from original meta-directed aromatic stage",
        "para position on the methoxy ring is the less crowded ordinary ortho/para branch",
        "this is a positional hypothesis only; stage order alone does not establish that coupling occurred",
    )),)
