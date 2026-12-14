# SPDX-License-Identifier: Apache-2.0
"""Textbook biallelic inheritance of explicitly stated, isolated traits."""

from dataclasses import dataclass
from fractions import Fraction
from itertools import product
from math import isqrt
import re
from string import ascii_uppercase


_PAIR = "(?:" + "|".join(f"[{c}{c.lower()}]{{2}}" for c in ascii_uppercase) + ")"
_GT = rf"(?<![A-Za-z])(?-i:{_PAIR}(?:[ \t]*{_PAIR})?)(?![A-Za-z])"
_MAG = r"(?:[0-9]{1,12}(?:\.[0-9]{1,12})?|\.[0-9]{1,12})"
_AMOUNT = rf"{_MAG}(?:\s*/\s*[0-9]{{1,12}}|\s*(?:%|percent))?"
_AMOUNT_END = r"(?![\w%/]|\.[0-9])"
_NUMBER = re.compile(rf"({_MAG})(?:\s*(?:/\s*([0-9]{{1,12}})|(%|percent)))?", re.I)
_FORBIDDEN = re.compile(
    r"\b(?:not|except|unless|given that|conditional|surviv\w*|viabil\w*|lethal\w*|penetrance|epista\w*|"
    r"codominan\w*|incomplete dominance|(?:sex|[xy])[- ]linked|mitochondrial|"
    r"recombin\w*|linkage|linked|mutagen\w*|engineer\w*|pathogen\w*|virus\w*|"
    r"assortative mating|nonrandom mating|inbred\w*|migration|immigration|emigration|"
    r"gene[- ]driv\w*|population suppression)\b", re.I,
)
_CROSS_PATTERNS = (
    re.compile(rf"({_GT})\s*(?:×|[xX]\b)\s*({_GT})"),
    re.compile(rf"({_GT})\s+(?:(?:(?:pea\s+)?plant|individual|parent)s?\s+)?"
               rf"(?:(?:is|are|was)\s+)?(?:crossed|mated|bred)\s+(?:with|to)\s+"
               rf"(?:(?:an?|the|another)\s+)?(?:(?:(?:pea\s+)?plant|individual|parent)\s+)?"
               rf"(?:(?:with\s+)?genotype\s+)?({_GT})", re.I),
    re.compile(rf"\b(?:parental genotypes|parents(?:'|’)? genotypes|two parents\s+have genotypes)\s*"
               rf"(?:(?:are|of)\s+|[:=]\s*)?({_GT})\s+and\s+({_GT})", re.I),
)
_MENDELIAN = re.compile(r"\b(?:Mendelian|autosomal|monohybrid|dihybrid|diploid|pea plants?|fruit flies)\b", re.I)
_OFFSPRING = re.compile(r"\b(?:offspring|progeny|seedlings?)\b", re.I)
_INDEPENDENT = re.compile(r"\b(?:independent assortment|assort(?:s|ed)? independently|unlinked loci|unlinked genes)\b", re.I)
_HWE = re.compile(r"\bHardy\s*[–—−-]\s*Weinberg\s+equilibrium\b", re.I)
_TWO_ALLELES = re.compile(r"\b(?:biallelic|two alleles|alleles? (?-i:[A-Z]) and (?-i:[a-z]))\b", re.I)
_DOMINANCE = re.compile(r"\bcomplete dominance\b", re.I)


@dataclass(frozen=True)
class _Event:
    kind: str
    target: tuple[str, ...] = ()


def _genotype(text: str) -> tuple[str, ...] | None:
    compact = re.sub(r"[ \t]+", "", text)
    if len(compact) not in (2, 4):
        return None
    pairs = [compact[i:i+2] for i in range(0, len(compact), 2)]
    if any(not p.isascii() or not p.isalpha() or p[0].upper() != p[1].upper() for p in pairs):
        return None
    if len({p[0].upper() for p in pairs}) != len(pairs):
        return None
    return tuple(sorted(("".join(sorted(p)) for p in pairs), key=str.upper))


def _number(text: str) -> Fraction | None:
    text = text.strip().replace("⁄", "/")
    match = _NUMBER.fullmatch(text)
    if not match:
        return None
    value = Fraction(match[1])
    if match[2]:
        divisor = int(match[2])
        if not divisor:
            return None
        value /= divisor
    if match[3]:
        value /= 100
    return value if 0 <= value <= 1 else None


def _target(question: str) -> _Event | None:
    # Only the requested event, not incidental genotype mentions in the prompt.
    requests = tuple(re.finditer(
        r"\b(?:what\s+(?:is\s+(?:the\s+)?)?|(?:calculate|determine|find)\s+(?:the\s+)?)"
        r"(?:expected\s+)?(?:probability|fraction|proportion|percentage|frequency)\b\s*",
        question, re.I,
    ))
    if len(requests) != 1:
        return None
    text = question[requests[0].end():].strip().rstrip("?.").strip()
    text = re.sub(r"\s+(?:in|among)\s+(?:(?:all|the|their|this)\s+)?(?:offspring|progeny|seedlings?|population)$", "", text, flags=re.I)
    text = re.sub(r"^(?:of\s+|that\s+|for\s+|in\s+|among\s+)+", "", text, flags=re.I)
    text = re.sub(r"^(?:(?:their|the|an?|all|these|those)\s+)?(?:offspring|progeny|seedlings?|individuals?|population)\b\s*",
                  "", text, flags=re.I)
    text = re.sub(r"^(?:(?:will|would)\s+)?(?:(?:be|are|is|have|has|having|carry|carrying|show|shows|express|exhibit)\s+)?"
                  r"(?:(?:the|an?|any)\s+)?", "", text, flags=re.I)
    if m := re.fullmatch(rf"(?:genotype\s+)?({_GT})(?:\s+(?:offspring|progeny|individuals?))?", text, re.I):
        result = _genotype(m[1])
        return _Event("genotype", result) if result else None
    if m := re.fullmatch(r"allele\s+([A-Za-z])(?:\s+in\s+(?:the\s+)?population)?", text, re.I):
        return _Event("allele", (m[1],))
    if re.fullmatch(r"heterozygo(?:us|tes?)", text, re.I):
        return _Event("heterozygous")
    if m := re.fullmatch(r"homozygous(?:\s+(dominant|recessive))?", text, re.I):
        return _Event("homozygous" + ("_" + m[1].casefold() if m[1] else ""))
    if m := re.fullmatch(r"(dominant|recessive)\s+phenotype", text, re.I):
        return _Event("phenotype_" + m[1].casefold())
    return None


def _same_loci(a, b):
    return tuple(p[0].upper() for p in a) == tuple(p[0].upper() for p in b)


def _supports(genotype, event: _Event):
    if event.kind == "genotype":
        return genotype == event.target
    pair = genotype[0]
    return {
        "heterozygous": pair[0] != pair[1],
        "homozygous": pair[0] == pair[1],
        "homozygous_dominant": pair.isupper(),
        "homozygous_recessive": pair.islower(),
        "phenotype_dominant": not pair.islower(),
        "phenotype_recessive": pair.islower(),
    }.get(event.kind, False)


def _cross(question: str, event: _Event):
    if not _OFFSPRING.search(question) or not _MENDELIAN.search(question):
        return None
    crosses = set()
    for pattern in _CROSS_PATTERNS:
        for match in pattern.finditer(question):
            p, q = map(_genotype, match.groups())
            if p is None or q is None or not _same_loci(p, q):
                return None
            crosses.add(tuple(sorted((p, q))))
    if len(crosses) != 1:
        return None
    p, q = next(iter(crosses))
    if event.kind == "genotype":
        if not _same_loci(event.target, p):
            return None
    elif len(p) != 1 or event.kind == "allele":
        return None
    # A lower-case allele is a label. A phenotypic assertion needs an explicit
    # complete-dominance premise, even if notation convention suggests it.
    if _needs_dominance(event) and not _dominance_for(question, p[0][0].upper()):
        return None
    if len(p) == 2 and not _independent_loci(question, (p[0][0].upper(), p[1][0].upper())):
        return None
    children = tuple(tuple("".join(sorted((a, b))) for a, b in zip(s, t))
                     for s, t in product(product(*p), product(*q)))
    hits = sum(_supports(x, event) for x in children)
    rule = "mendelian_segregation" if len(p) == 1 else "mendelian_independent_assortment"
    return Fraction(hits, len(children)), rule, (
        f"parents={','.join(p)} × {','.join(q)}", f"event={event.kind}:{','.join(event.target)}",
        f"matching_gamete_pairs={hits}/{len(children)}",
    )


def _dominance_for(question: str, locus: str):
    explicit = tuple(re.finditer(r"\b((?-i:[A-Z]))\s+(?:is\s+)?(?:completely|fully)\s+dominant\s+to\s+((?-i:[a-z]))\b", question, re.I))
    if explicit:
        return all((m[1], m[2]) == (locus, locus.lower()) for m in explicit)
    return bool(_DOMINANCE.search(question))


def _needs_dominance(event: _Event):
    return event.kind.startswith("phenotype_") or event.kind in {"homozygous_dominant", "homozygous_recessive"}


def _independent_loci(question: str, loci: tuple[str, str]):
    if not _INDEPENDENT.search(question):
        return False
    statements = re.findall(
        r"\b(?:loci|genes)\s+([a-z])\s+and\s+([a-z])\s+(?:assort(?:s|ed)? independently|(?:are|were) unlinked)\b",
        question, re.I,
    )
    return all({a.upper(), b.upper()} == set(loci) for a, b in statements)


def _rational_root(value: Fraction) -> Fraction | None:
    numerator, denominator = isqrt(value.numerator), isqrt(value.denominator)
    if numerator**2 == value.numerator and denominator**2 == value.denominator:
        return Fraction(numerator, denominator)
    return None


def _equilibrium(question: str, event: _Event):
    if not _HWE.search(question) or not _TWO_ALLELES.search(question):
        return None
    # Infer p/q only from the actual named allele, never from the first
    # plausible percentage in the sentence.
    weights = set()
    loci = set()
    for m in re.finditer(rf"\bfrequency\s+of\s+(?:the\s+)?allele\s+([A-Za-z])\s*(?:is|=|:)\s*({_AMOUNT}){_AMOUNT_END}", question, re.I):
        allele, amount = m.groups()
        value = _number(amount)
        if value is None:
            return None
        loci.add(allele.upper())
        weights.add(value if allele.islower() else 1-value)
    for m in re.finditer(rf"\bfrequency\s+of\s+(?:the\s+)?genotype\s+({_GT})\s*(?:is|=|:)\s*({_AMOUNT}){_AMOUNT_END}", question, re.I):
        genotype, amount = m.groups()
        pairs, value = _genotype(genotype), _number(amount)
        if pairs is None or len(pairs) != 1 or value is None or pairs[0][0] != pairs[0][1]:
            return None
        root = _rational_root(value)
        if root is None:
            return None
        loci.add(pairs[0][0].upper())
        weights.add(root if pairs[0].islower() else 1-root)
    for m in re.finditer(r"\balleles\s+((?-i:[A-Z]))\s+and\s+((?-i:[a-z]))\b", question, re.I):
        if m[1].lower() != m[2]:
            return None
        loci.add(m[1])
    if len(loci) != 1:
        return None
    locus, = loci
    for m in re.finditer(rf"\bfrequency\s+of\s+(?:the\s+)?recessive phenotype\s*(?:is|=|:)\s*({_AMOUNT}){_AMOUNT_END}", question, re.I):
        value = _number(m[1])
        if value is None or not _dominance_for(question, locus):
            return None
        root = _rational_root(value)
        if root is None:
            return None
        weights.add(root)
    if len(weights) != 1:
        return None
    q, = weights
    p = 1 - q
    if event.kind == "allele":
        target, = event.target
        if target.upper() != locus:
            return None
        value = p if target.isupper() else q
    else:
        if event.kind == "genotype" and not _same_loci(event.target, (locus*2,)):
            return None
        if _needs_dominance(event) and not _dominance_for(question, locus):
            return None
        states = ((locus*2, p*p), (locus+locus.lower(), 2*p*q), (locus.lower()*2, q*q))
        value = sum((f for genotype, f in states if _supports((genotype,), event)), Fraction())
    return value, "hardy_weinberg_biallelic_equilibrium", (
        f"locus={locus}", f"p={p}", f"q={q}", f"event={event.kind}:{','.join(event.target)}",
    )


def find_inheritance_laws(question: str, choices: tuple[str, ...]) -> tuple[tuple[int, str, float, str | None, tuple[str, ...]], ...]:
    """Return a proof only for an explicit event with unique numerical support."""
    if not 0 < len(question) <= 4000 or _FORBIDDEN.search(question):
        return ()
    event = _target(question)
    if event is None:
        return ()
    result = _equilibrium(question, event) if _HWE.search(question) else _cross(question, event)
    if result is None:
        return ()
    probability, law, trace = result
    hits = [i for i, answer in enumerate(choices) if _number(answer) == probability]
    return ((hits[0], law, float(probability), "probability", (*trace, f"probability={probability}")),) if len(hits) == 1 else ()
