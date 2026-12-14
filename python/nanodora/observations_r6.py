# SPDX-License-Identifier: Apache-2.0
"""Classify observed immune phenomena and evaluate direct enzyme definitions."""
import re
from unicodedata import normalize


def _text(s):
    return " ".join(normalize("NFKC", s).casefold().split()).strip(" .")


_LABELS = {
    "variable": r"somatic (?:hypermutation|mutation)|shm",
    "constant": r"(?:isotype|class)[ -]switch(?:ing)?(?: recombination)?|csr",
    "assembly": r"v[ -(]*d[ )-]*j (?:recombination|rearrangement)",
    "complement": r"complement activation|activation of complement",
}


def _immune(q, options):
    if not re.search(r"\b(?:what|which) (?:immunological |biological |molecular |cellular )?"
                     r"(?:mechanism|process|phenomenon|event)\b[^?.!]{0,95}\?$",q):
        return ()
    if re.search(r"\b(?:not|no|absen\w*|except|least|prevent|induce|inhibit)\b", q):
        return ()
    labels = [next((k for k,v in _LABELS.items() if re.fullmatch(v,c)), None) for c in options]
    if None in labels or len(set(labels)) != len(labels):
        return ()
    late = re.search(r"\b(?:germinal (?:center|centre)s?|secondary lymphoid (?:organs?|tissues?)|"
                     r"peyer(?:'s|s)? patches|activated b[- ]cells?)\b", q)
    early = re.search(r"\b(?:immature b[- ]cells?|pro[- ]?b cells?|pre[- ]?b cells?|bone marrow)\b", q)
    variable = re.search(r"\b(?:variable (?:heavy |light )?(?:chain|region)|v[- ]region|"
                         r"(?:heavy|light)[- ]chain variable|ig[hk]v)\b", q)
    constant = re.search(r"\b(?:constant (?:region|domain)|isotype|antibody class)\b",q)
    if bool(late) == bool(early) or bool(variable) == bool(constant):
        return ()
    if late and variable and re.search(r"\b(?:proliferat\w*|clonal expansion|dividing|expanded clone)\b",q) and re.search(
        r"\b(?:high (?:variability|diversity)|point mutations?|sequence divers\w*|accumulat\w* mutations?)\b",q
    ):
        concept = "variable"
        evidence = (
            "conditional on a related proliferating population in a secondary lymphoid compartment",
            "diversification in a previously assembled variable region fits somatic mutation best",
            "bulk variability alone would not establish within-clone mutation",
        )
    elif late and constant and re.search(r"\b(?:switch\w*|chang\w*|replac\w*)\b",q):
        concept = "constant"
        evidence = ("post-activation change of the constant region determines the antibody class",)
    elif early and variable and re.search(r"\b(?:joining|join|assembly|assemble)\b.{0,35}\bsegments?\b",q):
        concept = "assembly"
        evidence = ("primary assembly of the variable region by segment joining during development",)
    else:
        return ()
    if concept not in labels:
        return ()
    return ((labels.index(concept), "immune_compartment_and_antibody_region", concept, None,
             evidence + ("https://www.ncbi.nlm.nih.gov/books/NBK10757/",)),)


# A protective biological effect at a different level, e.g. genomic stability,
# is not an incompatible definition of catalytic activity.
_SUBSTRATES = (
    (r"(?:exo|endo)?(?:ribo|deoxyribo)?nuclease",r"(?:(?:ss|ds)?(?:dna|rna)|nucleic acids?)"),
    (r"protease|peptidase",r"peptides?|proteins?"),
    (r"lipase",r"triglycerides?|triacylglycerols?"),
)
_PREVENT = r"(?:prevents?|blocks?|stops?) (?:the )?(?:breakdown|cleavage|degradation|hydrolysis) of "
_ACTION = re.compile(r"\b(?:design|construct|engineer|optimize|troubleshoot|protocol|plasmid|mutant|transfection|assay)\w*\b")


def _negative_definition(q,options):
    if not re.search(r"\b(?:statements?|claims?|definitions?)\b",q) or not re.search(
            r"\b(?:correct except|true except|is (?:false|incorrect))\s*[?:]*$",q):
        return ()
    if re.search(r"\b(?:not|never)\b",q) or any(_ACTION.search(x) for x in (q,*options)):
        return ()
    inconsistent = []
    for i, option in enumerate(options):
        for enzyme, substrate in _SUBSTRATES:
            pattern = (rf"\b(?:active|catalytically active) (?:{enzyme})(?: complex)? "
                       rf"(?:(?:that|which) )?{_PREVENT}(?:its |the )?(?:{substrate})(?:[.?!]|$)")
            if re.search(pattern,option) and not re.search(r"\b(?:not|never|inhibitor|indirectly|other enzymes?)\b",option):
                inconsistent.append(i)
                break
    if len(inconsistent) != 1:
        return ()
    return ((inconsistent[0],"direct_hydrolase_action_exception","opposed catalytic action",None,(
        "read the exception as a claim about direct catalytic action on the named substrate",
        "an active hydrolase cleaves its substrate, the opposite of blocking that cleavage",
        "does not decide indirect protective effects or validate every unrelated statement",
        "https://www.ncbi.nlm.nih.gov/mesh/D005092",
    )),)


def find_observations_r6(question,choices):
    if not isinstance(question,str) or not 0 < len(question) <= 1800 or not 2 <= len(choices) <= 8:
        return ()
    if not all(isinstance(c,str) and 0 < len(c) <= 820 for c in choices):
        return ()
    q,options=_text(question),tuple(map(_text, choices))
    return _immune(q,options) or _negative_definition(q,options)
