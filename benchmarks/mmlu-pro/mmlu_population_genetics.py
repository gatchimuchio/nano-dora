# SPDX-License-Identifier: Apache-2.0
"""Classroom population genetics from explicit equilibrium assumptions."""
from fractions import Fraction
from math import isqrt
import re

_NUM = r"(?:\d{1,6}(?:\.\d{1,8})?|\.\d{1,8}|\d{1,6}/[1-9]\d{0,5})"
_RATE = rf"({_NUM})(\s*%)?"
_ASK = r"(?:what (?:is|will be)|calculate|determine|find|predict)"
_TARGET = r"(?:the )?(?:expected )?(frequency|proportion|percentage|fraction) of (?:the )?(homozygous dominant|heterozygous|homozygous recessive|dominant allele|recessive allele|dominant phenotype|recessive phenotype)(?: individuals| genotype| genotypes)?"

def _rate(num, percent):
    return Fraction(num) / (100 if percent else 1)

def _choice_rate(s):
    m = re.fullmatch(_RATE, s.strip().removesuffix("."))
    if not m:
        return None
    try:
        return _rate(*m.groups())
    except (ValueError, ArithmeticError):
        return None

def _select(choices, value, rule, trace):
    hits = [i for i,s in enumerate(choices) if _choice_rate(s) == value]
    if len(hits) == 1:
        return hits[0], "population_genetics_"+rule, trace, str(value)

def _square_root(x):
    a,b = isqrt(x.numerator),isqrt(x.denominator)
    if a*a==x.numerator and b*b==x.denominator:
        return Fraction(a,b)
    return None

def infer(question, choices):
    # Do not introduce equilibrium, phenotypic dominance or population
    # assumptions when the question does not state the model.
    if not isinstance(question,str) or len(question)>1500:
        return None
    q = " ".join(question.lower().replace("–","-").replace("−","-").split()).rstrip("?.")
    if not re.search(r"\bhardy[ -]weinberg\b",q):
        return None
    if re.search(r"\b(?:violat\w*|selection|migration|mutation|linkage|sex.linked|inbreeding|lethal|incomplete|codominant|multiple alleles)\b",q):
        return None
    # Recessive autosomal phenotype gives q^2; X-linked recessive
    # male prevalence gives q in the simple equilibrium model.
    if m := re.fullmatch(rf"(?:a certain |an? )?autosomal recessive trait is expressed in {_RATE} of (?:a|the) population\. assuming (?:that )?(?:a|the) population is in hardy[ -]weinberg equilibrium, what (?:percent|percentage|fraction|proportion) of (?:a|the) population (?:are|will be) carriers but do not express the trait",q):
        f = _rate(*m.groups())
        if 0 <= f <= 1:
            allele = _square_root(f)
            if allele is not None:
                return _select(choices,2*allele*(1-allele),"autosomal_carriers",f"q^2={f}; q={allele}; P(Aa)=2q(1-q)")
        return None
    if m := re.fullmatch(r"if an? x-linked recessive (?:disorder|trait) is in hardy[ -]weinberg equilibrium and the incidence in males equals (\d{1,6}) in (\d{1,8}), then the expected incidence of affected homozygous females would be _+",q):
        a,b=map(int,m.groups())
        if 0 <= a <= b and b:
            qf=Fraction(a,b)
            hits=[]
            for i,c in enumerate(choices):
                c=c.strip().replace(",","")
                n=re.fullmatch(r"(\d{1,6}) in ([0-9 ]{1,16})",c)
                if n:
                    x,y=int(n[1]),int(n[2].replace(" ",""))
                    if y and Fraction(x,y)==qf*qf:hits.append(i)
            if len(hits)==1:
                return hits[0],"population_genetics_x_linked",f"male hemizygote frequency q={qf}; female homozygote probability q^2",str(qf*qf)
        return None
    # Explicit complete dominance needed for phenotype -> allele inference.
    # The recessive phenotype is not equated to a genotype without it.
    pattern = (
        rf"(?:in|for|assuming) (?:a )?population (?:in|at|under) hardy[ -]weinberg equilibrium[,.:]? "
        rf"(?:the )?(?:frequency|proportion|fraction|percentage) of (?:the )?"
        rf"(dominant allele|recessive allele|homozygous dominant|homozygous recessive)"
        rf"(?: individuals| genotype)? (?:is|=) {_RATE}[,.]? "
        rf"{_ASK} {_TARGET}"
    )
    m = re.fullmatch(pattern,q)
    if m is None:
        pattern = (
            rf"(?:a |the )?population (?:is )?(?:in|at) hardy[ -]weinberg equilibrium[.,] "
            rf"(?:the )?(?:frequency|proportion|fraction|percentage) of (?:the )?"
            rf"(dominant allele|recessive allele|homozygous dominant|homozygous recessive)"
            rf"(?: individuals| genotype)? (?:is|=) {_RATE}[,.]? "
            rf"{_ASK} {_TARGET}"
        )
        m = re.fullmatch(pattern,q)
    if not m:
        return None
    source, number, percent, target_format, target = m.groups()
    try:
        f = _rate(number,percent)
        if not 0 <= f <= 1:
            return None
        if source.startswith("homozygous"):
            f = _square_root(f)
            if f is None:
                return None # no implicit approximate rounding
        p = f if source.endswith("dominant") or source=="dominant allele" else 1-f
        q = 1-p
        values = {"dominant allele":p,"recessive allele":q,
                  "homozygous dominant":p*p,"heterozygous":2*p*q,
                  "homozygous recessive":q*q}
        if target not in values:
            return None
        # A numeric option with no percent sign can be a conventional
        # percentage value only if the target explicitly asks percentage.
        options = tuple(x if "%" in x or target_format!="percentage" else x.strip().rstrip(".")+"%" for x in choices)
        return _select(options,values[target],"equilibrium",f"p={p}, q={q}, p+q=1; genotype probabilities p^2,2pq,q^2")
    except (ValueError, ArithmeticError, TypeError):
        return None

