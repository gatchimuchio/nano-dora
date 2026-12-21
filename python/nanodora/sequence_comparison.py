# SPDX-License-Identifier: Apache-2.0
"""Textbook comparison of complete, supplied coding strings.

This is a bounded sequence-identity/statistical comparison, not a sequence
generator, expression predictor, or experimental design procedure. Only an
explicit reference amino-acid sequence in an ordinary human-protein context
and an explicitly named standard laboratory host are within scope.
"""
from itertools import product
import re

# Standard internal genetic-code assignments (NCBI translation table 11).
_CODONS = tuple(map("".join, product("TCAG", repeat=3)))
_CODE = dict(zip(_CODONS,
    "FFLLSSSSYY**CC*WLLLLPPPPHHQQRRRRIIIMTTTTNNKKSSRRVVVVAAAADDEEGGGG",
    strict=True))
# Published descriptive E. coli frequency profiles (per thousand,
# multiplied by ten to preserve the originally reported decimal exactly).
# Order matches _CODONS. A strain-specific expression claim is NOT made.
_SPECIES = (
    244,139,174,129,131,97,131,82,216,117,20,3,59,55,11,134,
    145,95,56,374,95,62,91,145,124,73,144,267,159,140,48,79,
    296,194,133,237,131,189,151,136,293,203,372,153,132,143,71,40,
    216,131,131,199,189,216,230,211,337,179,351,194,237,206,136,123,
)
_W3110 = (
    222,165,138,136,84,86,70,89,161,122,20,2,51,64,9,152,
    110,111,38,531,70,55,84,234,130,98,154,290,210,223,35,54,
    304,252,42,278,88,235,69,144,176,216,336,103,87,161,20,11,
    182,153,109,263,152,257,201,339,322,191,397,180,247,298,79,110,
)
_PROFILES = tuple(dict(zip(_CODONS, p, strict=True)) for p in (_SPECIES,_W3110))
_REFERENCE = re.compile(r"\bamino acid sequence(?: of [^:\n]{1,180})?\s+(?:is\s+)?(?:as follows\s*)?:\s*\n?([A-Z\s]+)(?=\n\s*\n|$)",re.I)
_SCOPE_EXCLUDE = re.compile(r"\b(?:virus\w*|viral|infect\w*|pathogen\w*|toxin\w*|virulen\w*|weapon\w*|antigen\w*|immune\s+evasion|host\s+range|resistance|gain.of.function)\b",re.I)
_AA = frozenset("ACDEFGHIKLMNPQRSTVWY")


def _dominates(a, b):
    # No arbitrary score or compensating trade-off: every differing position
    # must be at least as frequent under BOTH published profiles.
    return (all(profile[x] >= profile[y] for profile in _PROFILES
                for x, y in zip(a,b,strict=True)) and
            all(any(profile[x] > profile[y] for x,y in zip(a,b,strict=True))
                for profile in _PROFILES))


def find_sequence_comparison(question, choices):
    if not isinstance(question,str) or len(question)>6000 or not 2<=len(choices)<=8:
        return ()
    if not all(isinstance(c,str) and 0<len(c)<=16000 for c in choices):
        return ()
    text=" ".join(question.casefold().split())
    if (_SCOPE_EXCLUDE.search(question) or
        not re.search(r"\bhuman\s+[^.!?]{1,65}\bprotein\b",text) or
        not re.search(r"\b(?:e\.\s*coli|escherichia coli)\s+bl21\b",text) or
        not re.search(r"\b(?:quickly|fastest|rapidly|rapid production|codon usage)\b",text) or
        not re.search(r"\b(?:which one|which sequence|which candidate|which of the)\b",text)):
        return ()
    # The sequence has to be an explicitly delimited observation, not an
    # extracted fragment of narrative or inferred biological information.
    matches=list(_REFERENCE.finditer(question))
    if len(matches)!=1:
        return ()
    target="".join(matches[0].group(1).split()).upper()
    if not 2<=len(target)<=5000 or not set(target)<=_AA or target[0]!="M":
        return ()
    normalized=tuple("".join(c.split()).upper() for c in choices)
    if (len(set(normalized))!=len(normalized) or
            any(not re.fullmatch(r"[ACGT]+",c) or len(c)!=3*(len(target)+1) or not c.startswith("ATG") for c in normalized)):
        return ()
    candidates=tuple(tuple(c[k:k+3] for k in range(0,len(c),3)) for c in normalized)
    valid=[i for i,c in enumerate(candidates) if "".join(_CODE[x] for x in c)==target+"*"]
    if not valid:
        return ()
    if len(valid)==1:
        winner=valid[0]
        reason="only complete candidate reproduces the supplied amino-acid string"
    else:
        winners=[i for i in valid if all(i==j or _dominates(candidates[i],candidates[j]) for j in valid)]
        if len(winners)!=1:
            return ()
        winner=winners[0]
        reason="unique positionwise concordant descriptive-frequency dominance among exact string matches"
    return ((winner,"reference_sequence_statistical_comparison",reason,None,(
        "reference and every candidate checked as complete unambiguous strings",
        "the statistical comparison uses two published E. coli profiles, not BL21-specific expression data",
        "conditional textbook ranking only; actual protein production, folding or yield is not established",
        "https://www.ncbi.nlm.nih.gov/IEB/ToolBox/C_DOC/lxr/source/data/gc.prt",
        "https://www.kazusa.or.jp/codon/cgi-bin/showcodon.cgi?species=37762",
        "https://www.kazusa.or.jp/codon/cgi-bin/showcodon.cgi?species=316407",
    )),)
