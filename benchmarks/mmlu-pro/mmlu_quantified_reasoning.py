# SPDX-License-Identifier: Apache-2.0
"""Finite model test for monadic first-order argument entailment.

Universal premises don't imply existence; every existential and individual
must have an admissible witness. No closed-world or lexical world facts.
"""
import re
from mmlu_model_support import clean
P=r"[a-z][a-z0-9-]*(?: [a-z][a-z0-9-]*){0,3}"
FORBIDDEN={"and","or","if","not","all","some","no","only","every","none","are","is","except","unless","must","may","might","could","were","was","will"}
def pred(s):
    s=re.sub(r"^(?:a|an|the) ","",s.strip())
    if any(w in FORBIDDEN for w in s.split()) or not re.fullmatch(P,s):
        raise ValueError("unsupported predicate")
    # Preserve exact spelling; avoid guessing whether unrelated words co-refer.
    return s
def _parse(s):
    s=clean(s).strip()
    # Explicit swap for Only A are B: B implies A, not conversely.
    m=re.fullmatch(rf"only ({P}) (?:are|is) ({P})",s)
    if m:return ("all",pred(m[2]),pred(m[1]))
    m=re.fullmatch(rf"(?:all|every) ({P}) (?:are|is) not ({P})",s)
    if m:return ("no",pred(m[1]),pred(m[2]))
    m=re.fullmatch(rf"(?:all|every) ({P}) (?:are|is) ({P})",s)
    if m:return ("all",pred(m[1]),pred(m[2]))
    m=re.fullmatch(rf"no ({P}) (?:are|is) ({P})",s)
    if m:return ("no",pred(m[1]),pred(m[2]))
    m=re.fullmatch(rf"(?:some|at least one) ({P}) (?:are|is) not ({P})",s)
    if m:return ("some_not",pred(m[1]),pred(m[2]))
    m=re.fullmatch(rf"(?:some|at least one) ({P}) (?:are|is) ({P})",s)
    if m:return ("some",pred(m[1]),pred(m[2]))
    m=re.fullmatch(rf"(?:some|at least one) ({P}) exists?",s)
    if m:a=pred(m[1]);return ("some",a,a)
    m=re.fullmatch(rf"no ({P}) exists?",s)
    if m:a=pred(m[1]);return ("no",a,a)
    m=re.fullmatch(rf"(?:individual|person) ([a-z][a-z0-9-]*) is (not )?({P})",s)
    if m:return ("named_not" if m[2] else "named",m[1],pred(m[3]))
    return None

def _sat(clauses):
    ps=sorted({p for k,a,b in clauses for p in ((b,) if k.startswith("named") else (a,b))})
    if len(ps)>12:raise ValueError("too many predicates")
    idx={p:i for i,p in enumerate(ps)}
    patterns=[mask for mask in range(1<<len(ps))]
    def bit(mask,p):return bool(mask&(1<<idx[p]))
    for k,a,b in clauses:
        if k=="all":patterns=[v for v in patterns if not bit(v,a) or bit(v,b)]
        elif k=="no":patterns=[v for v in patterns if not(bit(v,a) and bit(v,b))]
    if not patterns:return False
    for k,a,b in clauses:
        if k in ("some","some_not") and not any(bit(v,a) and bit(v,b)==(k=="some") for v in patterns):return False
    for name in {a for k,a,b in clauses if k.startswith("named")}:
        constraints=[(b,k=="named") for k,a,b in clauses if k.startswith("named") and a==name]
        if not any(all(bit(v,p)==truth for p,truth in constraints) for v in patterns):return False
    return True
NEG={"all":"some_not","some_not":"all","no":"some","some":"no","named":"named_not","named_not":"named"}
def infer(question,choices):
    try:
        q=clean(question)
        m=re.fullmatch(r"(?:premises|given(?: the)? premises|assume(?: the following)? premises|statements)\s*:\s*(.+?)\s*[.;]\s*(?:which (?:of the following )?(?:conclusions?|statements?) (?:is (?:logically )?entailed|follows(?: logically)?|must be true)|what (?:logically follows|must be true))",q)
        if not m:return None
        prem=tuple(_parse(s) for s in re.split(r"\s*[.;]\s*",m[1].strip()))
        if not prem or len(prem)>30 or None in prem or not _sat(prem):return None
        hits=[]
        for i,c in enumerate(choices):
            cand=_parse(c)
            if cand is None:return None
            k,a,b=cand
            if not _sat((*prem,(NEG[k],a,b))):hits.append((i,cand))
        if len(hits)!=1:return None
        i,cand=hits[0]
        return i,"quantified_model_entailment","premises satisfiable; adjoining the negated conclusion has no admissible finite predicate type witnesses",str(cand)
    except (ValueError,OverflowError):return None
