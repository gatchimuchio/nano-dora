# SPDX-License-Identifier: Apache-2.0
"""Compare which channel observations require an already active lineage marker."""
import re
from unicodedata import normalize


def _norm(x):
    return " ".join(normalize("NFKC", x).casefold().split()).rstrip(".")


def _requires_visible(text):
    # A joint observation presupposes both channels. Absence does not.
    if re.fullmatch(r"(?:there is )?no (?:red|green) (?:signal|fluorescence)",text):
        return frozenset()
    if re.fullmatch(r"(?:green|red) signal co-?locali[sz]es with (?:the )?(?:green|red) signal",text):
        return frozenset(re.findall(r"\b(?:red|green)\b",text))
    if m:=re.fullmatch(r"(?:cytoplasmic|nuclear|membrane) locali[sz]ation of (?:the )?(red|green) signal",text):
        return frozenset((m[1],))
    if m:=re.fullmatch(r"(?:cell line-specific )?(red|green) signals? labels? (?:different )?organelles",text):
        return frozenset((m[1],))
    return None


def find_channel_observation_r6(question, choices):
    if not isinstance(question,str) or len(question)>1500 or not 2<=len(choices)<=8:
        return ()
    if not all(isinstance(x,str) and 0<len(x)<120 for x in choices):
        return ()
    q=_norm(question)
    if not re.search(r"\b(?:what is the first thing you notice|which observation is earliest)\?$",q):
        return ()
    if not all(re.search(p,q) for p in (
        r"\b(?:dedifferentiated|undifferentiated|pluripotent) cells?\b",
        r"\blineage[- ]specific promoter\b",
        r"\b(?:early embryo|blastocyst)\b",
    )) or re.search(r"\b(?:already|constitutive\w*|persistent|prior expression|mature|not|except|optimi\w*|fail\w*|troubleshoot\w*)\b",q):
        return ()
    marker = re.findall(r"\b(mraspberry|mcherry|egfp|gfp)\b[^.;]{0,40}lineage[- ]specific promoter\b",q)
    if len(marker)!=1:
        return ()
    inactive = "red" if marker[0] in ("mraspberry","mcherry") else "green"
    requirements = [_requires_visible(_norm(x)) for x in choices]
    if None in requirements:
        return ()
    hits = [i for i,needed in enumerate(requirements) if inactive not in needed]
    if len(hits)!=1:
        return ()
    if not requirements[hits[0]] and inactive not in _norm(choices[hits[0]]):
        # An off lineage marker cannot establish absence of a second signal.
        return ()
    return ((hits[0],"earliest_lineage_channel_presuppositions",inactive,None,(
        "assume the first observation precedes lineage commitment, with no residual marker",
        f"exclude statements presupposing a visible {inactive} lineage signal",
        "this is a compatibility ranking only; it does not predict activity in the independent channel",
        "early embryo apoptotic signals are variable, see https://pubmed.ncbi.nlm.nih.gov/11774377/",
    )),)
