# SPDX-License-Identifier: Apache-2.0
"""Natural monadic quantifiers compiled to finite countermodel tests."""
import re
from mmlu_model_support import clean
from mmlu_quantified_reasoning import _sat,NEG,pred

_P=r"[a-z][a-z0-9-]*(?: [a-z][a-z0-9-]*){0,4}"
_IRREGULAR={"people":"person","children":"child","men":"man","women":"woman","mice":"mouse"}
def category(s):
    s=pred(s)
    parts=s.split();w=parts[-1]
    if w in _IRREGULAR:w=_IRREGULAR[w]
    elif len(w)>5 and w.endswith("ies"):w=w[:-3]+"y"
    elif len(w)>5 and w.endswith(("ches","shes","sses","xes","zes")):w=w[:-2]
    elif len(w)>3 and w.endswith("s") and not w.endswith(("ss","us","is","ous")):w=w[:-1]
    return " ".join((*parts[:-1],w))

def clause(raw):
    s=clean(raw)
    s=re.sub(r"^it is not (?:true|the case) that all ","not all ",s)
    m=re.fullmatch(rf"(not all|all|every|each|no|none of the|some|at least one|only) ({_P}) (?:is|are) (not )?({_P})",s)
    if m:
        q,a,negative,b=m.groups();a,b=category(a),category(b)
        if q=="only":return None if negative else ("all",b,a)
        if q in ("all","every","each"):return ("no" if negative else "all",a,b)
        if q in ("no","none of the"):return None if negative else ("no",a,b)
        if q=="not all":return ("some" if negative else "some_not",a,b)
        return ("some_not" if negative else "some",a,b)
    if m:=re.fullmatch(rf"there (?:is|are) (?:some |at least one )?({_P}) (?:that|who) (?:is|are) (not )?({_P})",s):
        return "some_not" if m[2] else "some",category(m[1]),category(m[3])
    if m:=re.fullmatch(rf"(?:some|at least one|no) ({_P}) exists?",s):
        a=category(m[1]);return ("no" if s.startswith("no ") else "some",a,a)
    if m:=re.fullmatch(rf"(?:person |individual )?([a-z][a-z0-9-]*) is (not )?(?:a |an |the )({_P})",s):
        if m[1] not in {"all","every","each","no","none","some","only","it"}:
            return "named_not" if m[2] else "named",m[1],category(m[3])
    return None

def infer(question,choices):
    try:
        q=clean(question)
        m=re.fullmatch(r"(.+?)[.;]\s*(?:which(?: one)?(?: of the following)?(?: conclusion| statement| assertion| proposition)? (must be true|necessarily follows|follows(?: logically)?|is (?:logically )?entailed|is necessarily true|must be false|cannot be true|could be true|is possible)|what (logically follows|must be true))",q)
        if not m:return None
        raw=re.sub(r"^(?:premises|assumptions|statements|given(?: the following)?|suppose(?: that)?|assume(?: that)?):?\s+","",m[1])
        parts=re.split(r"\s*[.;]\s*",raw)
        ps=tuple(clause(p) for p in parts)
        if not 1<=len(ps)<=24 or None in ps or all(p[0].startswith("named") for p in ps) or not _sat(ps):return None
        mode=m[2] or m[3];hits=[]
        for i,c in enumerate(choices):
            p=clause(c)
            if p is None:return None
            k,a,b=p
            if mode in ("must be false","cannot be true"):valid=not _sat((*ps,p))
            elif mode in ("could be true","is possible"):valid=_sat((*ps,p))
            else:valid=not _sat((*ps,(NEG[k],a,b)))
            if valid:hits.append((i,p))
        if len(hits)!=1:return None
        i,p=hits[0]
        return i,"prose_quantified_entailment",f"{mode}; finite predicate types and named witnesses, no assumed existence: "+repr(ps),repr(p)
    except (ValueError,OverflowError,TypeError):return None
