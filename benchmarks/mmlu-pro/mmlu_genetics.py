# SPDX-License-Identifier: Apache-2.0
"""Finite Mendelian inheritance and Hardy-Weinberg derivations.

Only explicit assumptions of independent segregation, complete dominance,
or equilibrium are accepted. Every offered answer is checked as a quantity.
No phenotype or disease knowledge is inferred from the name of an allele.
"""
from fractions import Fraction as F
from itertools import product
from math import isqrt
import re

_NUM=r"[0-9]{1,8}(?:\.[0-9]{1,8})?"
_GENO=r"(?:[A-Z][A-Za-z]|[a-z]{2})"
def _clean(s):
    return " ".join(s.strip().replace("−","-").replace("×"," x ").split()).rstrip("?.").strip()

def _prob(s):
    s=s.strip().lower()
    m=re.fullmatch(r"("+_NUM+r")\s*(%|percent)?",s)
    if m:
        x=F(m[1])
        x=x/100 if m[2] else x
        return x if 0<=x<=1 else None
    m=re.fullmatch(r"([0-9]{1,8})\s*/\s*([1-9][0-9]{0,7})",s)
    if m:
        x=F(m[1])/F(m[2])
        return x if 0<=x<=1 else None
    return None

def _pick(c,rule,trace,value):
    values=list(map(_prob,c))
    if any(v is None for v in values):
        return None
    hits=[i for i,v in enumerate(values) if v==value]
    if len(hits)==1:
        return hits[0],"genetics_"+rule,trace,str(value)

def _genotype(s):
    if len(s)%2 or not 2<=len(s)<=8:
        return None
    p=tuple(s[i:i+2] for i in range(0,len(s),2))
    if any(not a.isalpha() or a[0].lower()!=a[1].lower() for a in p):
        return None
    if len({a[0].lower() for a in p})!=len(p):
        return None
    return tuple("".join(sorted(a)) for a in p)

def _cross(q,c):
    m=re.fullmatch(r"(?:in a mendelian cross, |in a cross with independent assortment, )?"
                   r"(?:two parents with genotypes|a cross between) ([A-Za-z]{2,8}) "
                   r"(?:and|x) ([A-Za-z]{2,8})(?: are crossed)?\. "
                   r"(?:what is the probability|what fraction) of (?:the )?(?:offspring|progeny) "
                   r"(?:will have|have|having|with) (?:the )?genotype ([A-Za-z]{2,8})",q,re.I)
    if m:
        a,b,t=map(_genotype,m.groups())
        if not (a and b and t and len(a)==len(b)==len(t)):
            return None
        loci=lambda v:tuple(x[0].lower() for x in v)
        if loci(a)!=loci(b) or loci(a)!=loci(t):
            return None
        if len(a)>1 and "independent assortment" not in q.lower():
            return None
        counts=[]
        for x,y,z in zip(a,b,t):
            outcomes=["".join(sorted((u,v))) for u,v in product(x,y)]
            counts.append(outcomes.count(z))
        p=F(1)
        for n in counts:p*=F(n,4)
        return _pick(c,"segregation",f"parent loci={a},{b}; target={t}; per-locus matching gamete pairs {counts}/4",p)
    m=re.fullmatch(r"(?:with complete dominance, |under complete dominance, )"
                   r"([A-Za-z]) is dominant over ([A-Za-z])\. "
                   r"(?:two parents with genotypes|a cross between) ([A-Za-z]{2}) (?:and|x) ([A-Za-z]{2})(?: are crossed)?\. "
                   r"what (?:fraction|proportion) of (?:the )?offspring (?:will|would) (?:show|express|have) the (dominant|recessive) phenotype",q,re.I)
    if m:
        dom,rec,a,b,target=m.groups()
        if dom!=rec.upper() or rec!=dom.lower() or dom==rec or not set(a+b)<={dom,rec}:
            return None
        recessive=sum(u==v==rec for u,v in product(a,b))
        p=F(recessive,4)
        if target.lower()=="dominant":p=1-p
        return _pick(c,"phenotype",f"four equally likely gamete pairs; recessive homozygotes={recessive}/4",p)

def _equilibrium(q,c):
    m=re.fullmatch(r"in a population (?:at|in) hardy[ -]weinberg equilibrium, "
                   r"the frequency of the (dominant|recessive) allele is ("+_NUM+r")(%)?\. "
                   r"what is the (?:expected )?frequency of (heterozygotes|homozygous dominant individuals|"
                   r"homozygous recessive individuals|the dominant allele|the recessive allele|"
                   r"individuals with the dominant phenotype|individuals with the recessive phenotype)",q,re.I)
    if m:
        f=_prob(m[2]+(m[3] or ""))
        if f is None:return None
        p=f if m[1].lower()=="dominant" else 1-f
        r=1-p
        target=m[4].lower()
        values={"heterozygotes":2*p*r,"homozygous dominant individuals":p*p,
                "homozygous recessive individuals":r*r,"the dominant allele":p,"the recessive allele":r}
        if target not in values:
            # Dominance of a named allele does not guarantee complete penetrance.
            return None
        return _pick(c,"equilibrium",f"p={p}; q={r}; p²,2pq,q²; p+q=1",values[target])
    m=re.fullmatch(r"in a population (?:at|in) hardy[ -]weinberg equilibrium, "
                   r"the frequency of homozygous recessive individuals is ("+_NUM+r")(%)?\. "
                   r"what is the (?:expected )?frequency of (the recessive allele|the dominant allele|heterozygotes)",q,re.I)
    if m:
        f=_prob(m[1]+(m[2] or ""))
        if f is None:return None
        a,b=isqrt(f.numerator),isqrt(f.denominator)
        if a*a!=f.numerator or b*b!=f.denominator:return None
        r=F(a,b); p=1-r
        target=m[3].lower()
        val={"the recessive allele":r,"the dominant allele":p,"heterozygotes":2*p*r}[target]
        return _pick(c,"equilibrium_inverse",f"q²={f}; q={r}; p={p}; 2pq={2*p*r}",val)

def infer(question,choices):
    if not isinstance(question,str) or len(question)>2048 or not 2<=len(choices)<=26:
        return None
    if any(not isinstance(c,str) or len(c)>128 for c in choices):
        return None
    q=_clean(question)
    try:return _cross(q,choices) or _equilibrium(q,choices)
    except (ValueError,ArithmeticError,TypeError):return None
