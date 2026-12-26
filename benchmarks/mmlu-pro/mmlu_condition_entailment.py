# SPDX-License-Identifier: Apache-2.0
"""Unkeyed natural-language statements -> exact propositional model tests.

No lexical world facts, no closed world, no treating a necessary condition
as sufficient, and no inferring a merely possible conclusion as entailed.
"""
from itertools import product
import re
from mmlu_model_support import clean

CONNECT=r"\b(?:if|unless|provided|when|whenever|only|either|neither|both|then|and|or|necessary|sufficient|entails|implies)\b"
ATOM=r"[a-z][a-z0-9' -]{0,100}"
def plain(s):return clean(s).strip().rstrip("!").replace(" ,",",")
def _atom(s):
    if not re.fullmatch(ATOM,s) or re.search(CONNECT,s):raise ValueError("not atomic")
    # Main auxiliary retained so possibility, necessity and indicative remain distinct.
    m=re.fullmatch(r"(.+?) (is|are|was|were|has|have|had|will|would|can|could|must|should|may|might) (not )?(.+)",s)
    if m:
        a,b,neg,c=m.groups()
        if re.search(r"\b(?:not|never|no)\b",a+" "+c):raise ValueError("nested/ambiguous polarity")
        return ("not",("atom",f"{a} {b} {c}")) if neg else ("atom",f"{a} {b} {c}")
    m=re.fullmatch(r"(.+?) (does not|do not|did not|does|do|did) (.+)",s)
    if m:
        subj,v,rest=m.groups()
        if re.search(r"\b(?:not|never|no)\b",subj+" "+rest):raise ValueError("ambiguous polarity")
        key=f"{subj} {v.split()[0]} {rest}"
        return ("not",("atom",key)) if v.endswith("not") else ("atom",key)
    if not re.fullmatch(r".+? (?:arrives?|leaves?|starts?|ends?|wins?|loses?|passes?|fails?|qualifies?|applies?|increases?|decreases?|rises?|falls?|opens?|closes?|occurs?|happens?|approves?|rejects?|pays?|receives?|submits?|accepts?|votes?|works?|attends?|studies?|runs?|succeeds?|participates?|expires?|holds?|requires?)(?: .+)?",s) or re.search(r"\b(?:not|never|no)\b",s):
        raise ValueError("nonclausal or ambiguous atom")
    # Bare finite predicates are opaque, not matched to tense/paraphrases.
    return ("atom",s)
def parse(s,depth=0):
    if depth>10:raise ValueError("nesting")
    s=plain(s)
    rec=lambda x:parse(x,depth+1)
    if s.startswith(("it is not the case that ","it is false that ")):
        return ("not",rec(s.split(" that ",1)[1]))
    if s.startswith("if "):
        m=re.fullmatch(r"if (.+?)(?:, then | then |, )(.+)",s)
        if not m:raise ValueError("missing consequent")
        return ("implies",rec(m[1]),rec(m[2]))
    if s.startswith("unless "):
        m=re.fullmatch(r"unless (.+?), (.+)",s)
        if not m:raise ValueError("missing consequent")
        return ("or",rec(m[1]),rec(m[2]))
    for phrase,op in (
        ("is a necessary and sufficient condition for","iff"),("is necessary and sufficient for","iff"),
        ("if and only if","iff"),("is a necessary condition for","reverse"),("is necessary for","reverse"),
        ("is a sufficient condition for","implies"),("is sufficient for","implies"),
        ("only if","implies"),("only when","implies"),("implies that","implies"),("entails that","implies"),
        ("provided that","reverse"),("whenever","reverse"),("if","reverse"),("unless","or")):
        sep=" "+phrase+" "
        if sep in s:
            if s.count(sep)!=1:raise ValueError("ambiguous condition")
            a,b=s.split(sep)
            if op=="reverse":return ("implies",rec(b),rec(a))
            return (op,rec(a),rec(b))
    # Explicit conjunction/disjunction of full clauses. Mixed chains need grouping,
    # which this grammar deliberately does not presume.
    if " and " in s and " or " in s:raise ValueError("mixed coordination")
    if s.startswith("neither ") and " nor " in s:
        a,b=s[8:].split(" nor ",1)
        return ("not",("or",rec(a),rec(b)))
    for sep,op,prefix in ((" and ","and","both "),(" but ","and",""),(" or ","or","either ")):
        if sep in s:
            if prefix:s=s.removeprefix(prefix)
            # Each branch must be a complete observable proposition.
            parts=[rec(x.strip().rstrip(",")) for x in s.split(sep)]
            out=parts[0]
            for part in parts[1:]:out=(op,out,part)
            return out
    return _atom(s)
def atoms(t):
    if t[0]=="atom":return {t[1]}
    return set().union(*(atoms(c) for c in t[1:]))
def truth(t,world):
    op=t[0]
    if op=="atom":return world[t[1]]
    if op=="not":return not truth(t[1],world)
    a,b=truth(t[1],world),truth(t[2],world)
    if op=="and":return a and b
    if op=="or":return a or b
    if op=="implies":return not a or b
    if op=="iff":return a==b
    raise ValueError("bad AST")
def _source(q):
    # Explicit premise/fact markers or a standalone set of premises before the
    # requested modal conclusion. Conjunction within each source is semantic.
    source=re.sub(r"\b(?:premises|facts|rules|conditions|assumptions)\s*:\s*","",q)
    cs=[parse(s) for s in re.split(r"\s*[.;]\s*",source) if s.strip()]
    if not 1<=len(cs)<=30:raise ValueError("premises")
    return cs
def models(ts,names=None):
    names=sorted(set().union(*(atoms(t) for t in ts)) if names is None else names)
    if len(names)>12:raise ValueError("model budget")
    out=[]
    for values in product((False,True),repeat=len(names)):
        world=dict(zip(names,values))
        if all(truth(t,world) for t in ts):out.append(world)
    return tuple(out)
def infer(question,choices):
    try:
        q=plain(question)
        # Hypothesis testing and missing sufficient premises require a separately
        # stated target; candidates are tested against the same all-model semantics.
        m=re.fullmatch(r"(.+)[.;]\s*conclusion\s*:\s*(.+)[.;]\s*which (?:of the following )?(additional (?:assumption|premise) (?:would make the conclusion (?:valid|follow logically)|is sufficient for the conclusion)|(?:statement|scenario) (?:would refute the conclusion|is a counterexample to the conclusion))",q)
        if m:
            prem=_source(m[1]);hyp=parse(m[2]);mode="assumption" if m[3].startswith("additional") else "counterexample"
        else:
            m=re.fullmatch(r"(.+)[.;]\s*which (?:of the following )?(?:statement|conclusion|proposition|scenario) (must be true|follows logically|is logically entailed|could be true|is possible|cannot be true|must be false)",q)
            if not m:return None
            prem=_source(m[1]);mode=m[2];hyp=None
        cand=[parse(c) for c in choices]
        names=set().union(*(atoms(t) for t in (*prem,*cand,*((hyp,) if hyp else ()))))
        worlds=models(prem,names)
        if not worlds:return None
        if hyp and (all(truth(hyp,w) for w in worlds) or not any(truth(hyp,w) for w in worlds)):return None
        hits=[]
        for i,t in enumerate(cand):
            sub=[w for w in worlds if truth(t,w)]
            if mode=="assumption":valid=bool(sub) and all(truth(hyp,w) for w in sub)
            elif mode=="counterexample":valid=bool(sub) and all(not truth(hyp,w) for w in sub)
            elif mode in ("must be true","follows logically","is logically entailed"):valid=len(sub)==len(worlds)
            elif mode in ("could be true","is possible"):valid=bool(sub)
            else:valid=not sub
            if valid:hits.append(i)
        if len(hits)!=1:return None
        j=hits[0]
        return j,"condition_"+mode.replace(" ","_"),f"{len(worlds)} satisfying assignments; tested complete candidate AST against all admissible premise worlds",repr(cand[j])
    except (ValueError,KeyError,OverflowError):return None
