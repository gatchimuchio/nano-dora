# SPDX-License-Identifier: Apache-2.0
"""Natural propositional clauses with present-tense agreement and XOR."""
import re
from mmlu_model_support import clean
from mmlu_condition_entailment import parse as old_parse,atoms,truth,models
_PRESENT={
"arrives":"arrive","leaves":"leave","starts":"start","ends":"end","wins":"win","loses":"lose","passes":"pass",
"fails":"fail","qualifies":"qualify","applies":"apply","increases":"increase","decreases":"decrease","rises":"rise",
"falls":"fall","opens":"open","closes":"close","occurs":"occur","happens":"happen","approves":"approve",
"rejects":"reject","pays":"pay","receives":"receive","submits":"submit","accepts":"accept","votes":"vote",
"works":"work","attends":"attend","studies":"study","runs":"run","succeeds":"succeed","participates":"participate",
"expires":"expire","holds":"hold","requires":"require",
}
_BASE=frozenset(_PRESENT.values())
_AUX=r"\b(?:is|are|was|were|has|have|had|did|does|do|will|would|can|could|must|should|may|might)\b"
def canonical(t):
    if t[0]=="atom":
        s=t[1]
        m=re.fullmatch(r"(.+?) (?:does|do) ([a-z]+)(?: (.+))?",s)
        if m and m[2] in _BASE:return ("atom",m[1]+" [present] "+m[2]+(" "+m[3] if m[3] else ""))
        if not re.search(_AUX,s):
            ms=[m for m in re.finditer(r"\b[a-z]+\b",s) if m[0] in _PRESENT]
            if len(ms)==1:
                m=ms[0];pre,post=s[:m.start()].strip(),s[m.end():].strip()
                if pre and pre not in ("a","an","the"):
                    return ("atom",pre+" [present] "+_PRESENT[m[0]]+(" "+post if post else ""))
        return t
    return (t[0],*(canonical(x) for x in t[1:]))

def parse(raw,depth=0):
    if depth>8:raise ValueError("nested")
    s=clean(raw);recur=lambda v:parse(v,depth+1)
    m=re.fullmatch(r"(?:either )?(.+?) or (.+?),? but not both",s)
    if m:
        a,b=recur(m[1]),recur(m[2]);return ("not",("iff",a,b))
    m=re.fullmatch(r"not both (.+?) and (.+)",s)
    if m:return ("not",("and",recur(m[1]),recur(m[2])))
    return canonical(old_parse(s))

def infer(question,choices):
    try:
        q=clean(question)
        m=re.fullmatch(r"(.+)[.;]\s*(?:which(?: one)?(?: of the following)?(?: statement| conclusion| proposition| scenario)? (must be true|is necessarily true|necessarily follows|follows logically|could be true|is possible|cannot be true|must be false)|what (must be true|logically follows))",q)
        if not m:return None
        raw=re.sub(r"^(?:premises|facts|rules|assumptions|given|assume|suppose)(?::| that)?\s+","",m[1])
        ps=tuple(parse(x) for x in re.split(r"\s*[.;]\s*",raw) if x)
        if not 1<=len(ps)<=20 or all(p[0]=="atom" for p in ps):return None
        cs=tuple(parse(x) for x in choices)
        names=sorted(set().union(*(atoms(x) for x in (*ps,*cs))))
        worlds=models(ps,names)
        if not worlds:return None
        mode=m[2] or m[3];hits=[]
        for i,c in enumerate(cs):
            vals=[truth(c,w) for w in worlds]
            v=any(vals) if mode in ("could be true","is possible") else not any(vals) if mode in ("must be false","cannot be true") else all(vals)
            if v:hits.append(i)
        if len(hits)!=1:return None
        i=hits[0]
        return i,"prose_propositional_models",f"{len(worlds)} complete satisfying assignments; explicit modal query {mode}",repr(cs[i])
    except (ValueError,KeyError,TypeError,OverflowError):return None
