# SPDX-License-Identifier: Apache-2.0
"""Rank descriptions of a visible label separately from a second channel."""
import re
from .channel_observation_r6 import _norm, _requires_visible


_MARKER = {"gfp": "green", "egfp": "green", "mcherry": "red", "mraspberry": "red"}
_LABEL = re.compile(r"\b(?:cells? (?:are |were )?label(?:l)?ed with|visible marker is) "
                    r"(?:(?:an?|the|soluble) )?(mraspberry|mcherry|e?gfp)\b")
_REQUEST = re.compile(r"\b(?:what is the first thing you notice|which observation is earliest|"
                      r"which observation requires the fewest assumptions)\?$")
_EXCLUDE = re.compile(r"\b(?:plasmid\w*|transfect\w*|vectors?|viral|infect\w*|pathogen\w*|"
                      r"design|protocol|improve|optim\w*|troubleshoot\w*|why|fail\w*|"
                      r"no|not|never|absence|undetectable|absent|negative|inactive|off|silent|"
                      r"targeted|targeting|membrane|nuclear|mitochondri\w*|nucleus|tether\w*|"
                      r"organelles?|localized|localised|fused to|fusion protein|secreted|"
                      r"prior to|before|already|exclusively|except|incorrect)\b")


def find_observation_scope(question, choices):
    """Conditional on the first visible frame. No claim about activation time."""
    if not isinstance(question, str) or not 2 <= len(choices) <= 8 or len(question) > 1600:
        return ()
    if any(not isinstance(c,str) or not 0 < len(c) < 120 for c in choices):
        return ()
    q = _norm(question)
    if not _REQUEST.search(q) or _EXCLUDE.search(q):
        return ()
    names = _LABEL.findall(q)
    if len(names) != 1 or len(re.findall(r"\b(?:mcherry|mraspberry|e?gfp)\b", q)) != 1:
        return ()
    if not re.search(r"\b(?:interested in|question of|studying|asks? about)\b[^.;?]{0,110}"
                     r"\b(?:co-?locali[sz]ation|overlap)\b", q):
        return ()
    if re.search(r"\b(?:signals? (?:co-?locali[sz]e[sd]?|overlap\w*)|"
                 r"observed (?:co-?locali[sz]ation|overlap))\b", q):
        return ()
    color = _MARKER[names[0]]
    other = "green" if color=="red" else "red"
    if not re.search(rf"\b{other} (?:marker|channel|signal)\b",q) and not (
            other=="green" and re.search(r"\bfitc\b",q)):
        return ()
    options = tuple(map(_norm,choices))
    visible = tuple(_requires_visible(s) for s in options)
    if None in visible or frozenset((color,other)) not in visible:
        return ()
    # The observer's interest in co-localization is not evidence of it.
    if any(s == frozenset((other,)) for s in visible):
        return ()
    if any(not s and re.search(rf"\bno {color}\b",c) for s,c in zip(visible,options)):
        return ()
    hits = [i for i,c in enumerate(options)
            if re.fullmatch(rf"cytoplasmic locali[sz]ation of (?:the )?{color} signal", c)]
    if len(hits)!=1 or any(re.fullmatch(rf"nuclear locali[sz]ation of (?:the )?{color} signal", c)
                           for c in options):
        return ()
    return ((hits[0],"first_visible_single_channel_distribution",color,None,(
        "interpret first as the first frame in which the stated label is visible",
        "assume a soluble untargeted marker with a cytoplasmic component, not exclusive localization",
        "the goal of observing overlap is not evidence of overlap or independent signal absence",
        "this conditional comparison cannot date expression or establish an absolute first event",
        "https://pubmed.ncbi.nlm.nih.gov/29439158/",
    )),)
