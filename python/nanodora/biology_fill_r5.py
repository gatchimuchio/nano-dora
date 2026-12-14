# SPDX-License-Identifier: Apache-2.0
"""Interpret explicitly observed dominant-negative phenotypes."""

import re
from unicodedata import normalize


_EXCLUDED = re.compile(
    r"\b(?:virus\w*|viral|virion\w*|virulen\w*|pathogen\w*|infect\w*|sars[- ]?cov\w*"
    r"|toxins?|bioweapon\w*|host[- ]range|transmissibility|antibiotic resistance"
    r"|plasmid\w*|transfect\w*|transgenic|crispr\w*|(?:gene|genome|genetic) engineering"
    r"|(?:how to|design|create|engineer)\s+(?:(?:an?|the)\s+)?(?:mutant|plasmid|vector|sequence|protocol))\b",
    re.I,
)
_DOMINANT_NEGATIVE = r"dominant[- ]negative"
_WILD = r"(?:wild[- ]type|wt)"
_ACTIVITY = r"(?:activity|function|phenotype|protein|subunits?|dimers?|complex)"
_DIRECT = re.compile(
    rf"\b(?:loss[- ]of[- ]function|loss of (?:activity|function)|inactivat\w*|inhibit\w*"
    rf"|impair\w*|interfer\w* with|sequester\w*|suppress\w*|trap\w*)\b"
    rf".{{0,45}}\b{_WILD}\s+{_ACTIVITY}\b"
    rf"|\b{_WILD}\s+{_ACTIVITY}\b.{{0,45}}"
    rf"\b(?:inactivat\w*|inhibit\w*|interfer\w* with|sequester\w*|suppress\w*"
    rf"|trapp\w*|lose\w* (?:activity|function)|loss[- ]of[- ]function)\b"
)
_HETERO_INTERFERENCE = re.compile(
    rf"\b(?:inactive|nonfunctional|non[- ]functional|defective)\s+(?:hetero)?"
    rf"(?:dimers?|complexes?|oligomers?)\b.{{0,80}}\b{_WILD}\b"
    rf"|\b{_WILD}\b.{{0,70}}\b(?:inactive|nonfunctional|non[- ]functional|defective)\s+"
    rf"(?:hetero)?(?:dimers?|complexes?|oligomers?)\b"
)
_EXPLICIT_NEGATION = re.compile(
    r"\b(?:does not|do not|no longer|without|not|never)\b.{0,52}\b(?:inhibit\w*|impair\w*|"
    r"interfer\w*|inactivat\w*|sequester\w*|suppress\w*|trap\w*|loss|reduce\w*)\b"
)


def _normalized(value):
    return " ".join(normalize("NFKC", value).casefold().split())


def find_biology_fill_r5(question, choices):
    """Rank explicit inhibition of wild-type activity, not a unique mechanism."""
    if not isinstance(question, str) or not 2 <= len(choices) <= 6:
        return ()
    if len(question) > 1800 or not all(isinstance(c, str) and 0 < len(c) <= 420 for c in choices):
        return ()

    q = _normalized(question)
    options = tuple(map(_normalized, choices))
    if any(_EXCLUDED.search(x) for x in (q, *options)):
        return ()
    if not all(re.search(p, q) for p in (
        rf"\b(?:acts? as|behaves? as|exhibits?|shows?|is|has)\s+(?:(?:an?|the)\s+)?{_DOMINANT_NEGATIVE}\b",
        r"\b(?:heterozygo\w*|coexpress\w*|co-express\w*)\b",
        r"\b(?:dimer\w*|oligomer\w*|multimer\w*|subunits?)\b",
    )):
        return ()

    ask = re.split(r"[.!;]", q)[-1]
    if not re.search(r"\b(?:which|what)\b", ask) or not re.search(
        r"\b(?:phenotype|activity|effect|observ\w*|outcome)\b", ask
    ) or re.search(r"\b(?:least|except|not|false|incorrect)\b", ask):
        return ()

    actors = re.findall(
        rf"\b(?:mutation|variant|allele)\s+([a-z0-9]{{1,12}})\b[^.;?]{{0,140}}?{_DOMINANT_NEGATIVE}\b",
        q,
    )
    asked = re.findall(r"\b(?:mutation|variant|allele)\s+([a-z0-9]{1,12})\s*\?$", ask)
    if actors and asked and set(actors).isdisjoint(asked):
        return ()

    def fits(option):
        if _EXPLICIT_NEGATION.search(option) or re.search(r"\b(?:gain[- ]of[- ]function|normal wild[- ]type phenotype)\b", option):
            return False
        return bool(_DIRECT.search(option) or _HETERO_INTERFERENCE.search(option))

    hits = [i for i, option in enumerate(options) if fits(option)]
    if not hits and re.search(r"\b(?:dimerization|oligomerization|multimerization) domain\b",q):
        compatible = [i for i,c in enumerate(options)
                      if re.search(r"\b(?:protein aggregation|nonproductive assemblies?|inactive complexes?)\b",c)
                      and re.search(r"\b(?:loss[- ]of[- ]function|reduced activity|loss of activity)\b",c)
                      and not re.search(r"\b(?:not|without|gain[- ]of[- ]function|wild[- ]type allele)\b",c)]
        if len(compatible)==1:
            return ((compatible[0],"dominant_negative_assembly_phenotype_model",
                     "aberrant protein association and loss of function",None,(
                         "mutation explicitly lies in an association domain and the phenotype is dominant-negative",
                         "choose the listed nonproductive association compatible with loss of assembled function",
                         "a protein phenotype does not imply inactivation of the unaltered allele",
                         "this ranks the stated alternatives and does not identify the actual molecular mechanism",
                     )),)
    if len(hits) != 1:
        return ()
    return ((hits[0], "dominant_negative_explicit_wild_type_interference",
             "dominant interference with wild-type activity", None,
             ("the stem already reports a dominant-negative effect in a heterozygote or coexpression context",
              "prefer the option with explicit suppression of wild-type activity over a mutant-only loss",
              "the qualitative choice does not prove degradation, aggregation, or any other specific mechanism",
              "background=https://pubmed.ncbi.nlm.nih.gov/2442619/")),)
