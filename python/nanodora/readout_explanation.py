# SPDX-License-Identifier: Apache-2.0
"""Conditional educational comparison of downstream readout hypotheses.

The result ranks explanatory scope, not the actual root cause. Only already
reported, non-infectious developmental observations and explicit qualitative
alternatives are evaluated; no intervention, sequence, procedure or design is
generated.
"""
import re
from unicodedata import normalize

_MARKERS={"egfp":"green","gfp":"green","mcherry":"red","mraspberry":"red"}
_EXCLUDE=re.compile(r"\b(?:virus\w*|viral|infect\w*|pathogen\w*|toxin\w*|virulen\w*|weapon\w*|antigen\w*|immune\s+evasion|host\s+range|resistance|gain.of.function|how to|repair|correct the|optimi[sz]\w*)\b")
_TARGET = re.compile(r"\b([a-z][a-z0-9_-]*)\s+(?:orf|coding sequence)\b[^;.!?]{0,80}?\bfused to (?:the )?(egfp|gfp|mcherry|mraspberry)\b")


def _norm(s):
    return " ".join(normalize("NFKC",s).casefold().split())


def find_readout_explanation(question, choices):
    if not isinstance(question,str) or len(question)>2500 or not 3<=len(choices)<=8:
        return ()
    if not all(isinstance(c,str) and 0<len(c)<=240 for c in choices):
        return ()
    q=_norm(question)
    options=tuple(map(_norm,choices))
    if any(_EXCLUDE.search(x) for x in (q,*options)):
        return ()
    if not (re.search(r"\b(?:developmental|development|differentiation)\b",q)
            and re.search(r"\b(?:most likely reason|most likely explanation|best explains)\b",q)
            and re.search(r"\b(?:confocal|fluorescence) (?:microscope|microscopy|imaging)\b",q)
            and re.search(r"\bwestern blot\b",q)
            and re.search(r"\b(?:total |both |target )?proteins? (?:give|gave|show|showed|produce|produced) (?:a )?signal proportional to (?:the )?(?:actin|loading control)\b",q)):
        return ()
    targets=_TARGET.findall(q)
    if len(targets)!=2 or len({x[0] for x in targets})!=2 or len({_MARKERS[x[1]] for x in targets})!=2:
        return ()
    absent=re.findall(r"\b(?:do not observe|did not observe|cannot observe|no|the absence of) (?:a |the )?(green|red) signal\b",q)
    if len(absent)!=1:
        return ()
    focus=next(((t,m) for t,m in targets if _MARKERS[m]==absent[0]),None)
    if focus is None:
        return ()
    target,marker=map(re.escape,focus)
    other=re.escape(next(t for t,m in targets if t!=focus[0]))
    categories=[]
    for c in options:
        # A hypothesis must denote one of the explanatory scopes explicitly,
        # with the correct subject. Unresolved alternatives prevent ranking.
        focus_target=bool(re.search(rf"\b{target}\b",c))
        focus_marker=bool(re.search(rf"\b{marker}\b",c))
        other_target=bool(re.search(rf"\b{other}\b",c))
        frame=bool(re.search(r"\b(?:not in (?:the )?frame|out of frame|different reading frames?)\b",c))
        if focus_target and focus_marker and frame and not other_target:
            categories.append("coupling")
        elif focus_target and focus_marker and re.search(r"\b(?:stuck|retained|localized|localised|located)\s+(?:in|at)\b",c) and not re.search(r"\b(?:not|never|degraded|quenched|nonfluorescent)\b",c):
            categories.append("localization")
        elif focus_target and other_target and re.search(r"\b(?:paracrine|autocrine|juxtacrine) relationship\b",c) and not re.search(r"\b(?:not|never)\b",c):
            categories.append("interaction")
        elif focus_target and other_target and re.search(r"\b(?:enhancer|promoter)\b",c) and re.search(r"\b(?:missing|absent|deleted)\b",c) and not focus_marker:
            categories.append("shared_upstream")
        else:
            return ()
    if len(categories)!=4 or set(categories)!={"coupling","localization","interaction","shared_upstream"}:
        return ()
    return ((categories.index("coupling"),"conditional_readout_explanatory_scope",
             "distinct downstream readout scope",None,(
                "assume the reported protein observation is representative of the upstream protein-production state; the individual contexts may differ",
                "compare the explicitly stated failure scope of each alternative with absence of the specified readout",
                "location and relationship alone do not entail absence of the fluorescent readout",
                "this ranks listed explanations conditional on the stated model; no actual mechanism or corrective action is established",
                "https://pmc.ncbi.nlm.nih.gov/articles/PMC4384825/",
                "https://pmc.ncbi.nlm.nih.gov/articles/PMC12079160/",
             )),)
