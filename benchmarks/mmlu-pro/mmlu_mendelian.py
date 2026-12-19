# SPDX-License-Identifier: Apache-2.0
"""Independent assortment: enumerate gametes and zygotes, not answer tables.

Only explicit diploid crosses with stated inheritance assumptions are eligible.
No linkage, penetrance, selection, sex linkage or population assumptions.
"""
from collections import Counter
from fractions import Fraction
from itertools import product
import re

def _genotype(s):
    if not re.fullmatch(r"[A-Za-z]{2,12}",s) or len(s)%2:
        raise ValueError
    pairs=[s[i:i+2] for i in range(0,len(s),2)]
    if any(a.lower()!=b.lower() for a,b in pairs):
        raise ValueError
    if len({p[0].lower() for p in pairs})!=len(pairs):
        raise ValueError
    return {p[0].lower():tuple(p) for p in pairs}

def _distribution(a,b):
    a,b=_genotype(a),_genotype(b)
    if a.keys()!=b.keys():
        raise ValueError
    loci=sorted(a)
    result=Counter()
    for x,y in product(product(*(a[k] for k in loci)),product(*(b[k] for k in loci))):
        result[tuple("".join(sorted((i,j))) for i,j in zip(x,y))]+=1
    return loci,result

def _fraction(s):
    s=s.strip().removesuffix(".")
    if re.fullmatch(r"\d+(?:\.\d+)?\s*%",s):
        return Fraction(s[:-1].strip())/100
    if re.fullmatch(r"\d+(?:\.\d+)?(?:/\d+)?",s):
        return Fraction(s)
    raise ValueError

def infer(question,choices):
    if len(question)>1600 or not re.search(r"(?i)\b(cross|crossed|offspring|progeny|gamete)\b",question):
        return
    q=" ".join(question.split()).replace("×"," x ").replace("✕"," x ")
    # Preserve allele case. Full clause binding avoids guessing whether a
    # genotype in an explanation is the parent or the desired offspring.
    m=re.fullmatch(r"(?:Assuming (?:independent assortment|the genes assort independently),? )?"
        r"(?:[Ii]n a cross (?:between )?|[Cc]onsider (?:a|the) cross )"
        r"([A-Za-z]{2,12})\s*(?:x|X|and)\s*([A-Za-z]{2,12})"
        r"(?:, assuming independent assortment)?[.,;]?\s+(?:[Ww]hat|[Cc]alculate the)"
        r" (?:is the )?(probability|fraction|proportion|percentage) (?:of|that) "
        r"(?:the )?(?:offspring|progeny) (?:will (?:be|have)|(?:with|having)) "
        r"(?:the genotype )?([A-Za-z]{2,12})\??",q)
    if not m:
        return
    try:
        loci,dist=_distribution(m[1],m[2])
        if len(loci)>1 and not re.search(r"(?i)independent(?: assortment|ly)",q):
            return
        target=_genotype(m[4])
        if set(loci)!=target.keys():
            return
        key=tuple("".join(sorted(target[k])) for k in loci)
        total=sum(dist.values())
        prob=Fraction(dist[key],total)
        hits=[i for i,c in enumerate(choices) if _fraction(c)==prob]
        if len(hits)==1:
            return hits[0],"mendelian_genotype",f"independent diploid gametes from {m[1]} x {m[2]}; zygote {m[4]} occurs {dist[key]}/{total}",str(prob)
    except (ValueError,ZeroDivisionError):
        return
