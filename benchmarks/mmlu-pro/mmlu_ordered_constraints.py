# SPDX-License-Identifier: Apache-2.0
"""Natural-language finite ordering constraints.

Explicit distinct positions, complete parsing of every source condition,
and possibility/necessity checked over all admissible permutations.
"""
from itertools import permutations
import re
from mmlu_model_support import clean, result

NAME=r"[a-z][a-z0-9-]{0,23}"
ORD={"first":1,"second":2,"third":3,"fourth":4,"fifth":5,"sixth":6,"seventh":7,"eighth":8}
NAMES=rf"{NAME}(?:\s*,\s*{NAME})+(?:,?\s+and\s+{NAME})?"
def _names(s):
    a=tuple(x.strip() for x in re.split(r"\s*,\s*(?:and\s+)?|\s+and\s+",s))
    if not 2<=len(a)<=8 or len(a)!=len(set(a)) or any(not re.fullmatch(NAME,x) or x in ("and","or","not") for x in a):raise ValueError("bad entities")
    return a

def _index(s,n):
    if s=="last":return n-1
    if s in ORD: return ORD[s]-1
    if s.startswith("position "):s=s[9:]
    if not re.fullmatch(r"[1-8]",s):raise ValueError("unknown position")
    return int(s)-1

def _clause(s,names):
    s=s.strip().removeprefix("and ")
    n=len(names)
    # All relative positions refer to the same declared left-to-right/first-to-last order.
    m=re.fullmatch(rf"({NAME}) (?:is|sits|stands|comes|finishes|is seated|is placed|is ranked) (not )?(?:in )?(?:the )?(first|second|third|fourth|fifth|sixth|seventh|eighth|last|position [1-8])(?: position| place)?",s)
    if m and m[1] in names:
        a=m[1];neg=bool(m[2]);p=_index(m[3],n)
        if not 0<=p<n:raise ValueError("position outside order")
        return lambda v:(v[a]==p)!=neg
    m=re.fullmatch(rf"({NAME}) (?:is|sits|stands|comes|finishes|ranks|is seated|is placed) (not )?(immediately )?(before|after|to the left of|to the right of|ahead of|behind|adjacent to|next to) ({NAME})",s)
    if m and m[1] in names and m[5] in names and m[1]!=m[5]:
        a,neg,imm,rel,b=m.groups()
        if rel in ("adjacent to","next to"):
            if imm:return None
            return lambda v:(abs(v[a]-v[b])==1)!=bool(neg)
        sign=1 if rel in ("before","to the left of","ahead of") else -1
        return lambda v:((sign*(v[b]-v[a])==1) if imm else (sign*(v[b]-v[a])>0))!=bool(neg)
    m=re.fullmatch(rf"({NAME}) (?:precedes|follows) ({NAME})",s)
    if m and m[1] in names and m[2] in names and m[1]!=m[2]:
        return (lambda v:v[m[1]]<v[m[2]]) if "precedes" in s else (lambda v:v[m[1]]>v[m[2]])
    m=re.fullmatch(rf"({NAME}) (?:is|sits|stands|is seated) (?:exactly )?([1-7]) (?:places?|positions?|seats?) (before|after|to the left of|to the right of|ahead of|behind) ({NAME})",s)
    if m and m[1] in names and m[4] in names and m[1]!=m[4]:
        a,k,r,b=m.groups();sign=1 if r in ("before","to the left of","ahead of") else -1
        return lambda v:sign*(v[b]-v[a])==int(k)
    m=re.fullmatch(rf"there (?:is|are) (?:exactly )?(\d) (?:people|persons?|seats?|positions?) between ({NAME}) and ({NAME})",s)
    if m and m[2] in names and m[3] in names and m[2]!=m[3]:
        return lambda v:abs(v[m[2]]-v[m[3]])==int(m[1])+1
    m=re.fullmatch(rf"({NAME}) (?:is|sits|stands|is seated) (?:strictly )?between ({NAME}) and ({NAME})",s)
    if m and all(x in names for x in m.groups()) and len(set(m.groups()))==3:
        a,b,c=m.groups();return lambda v:min(v[b],v[c])<v[a]<max(v[b],v[c])
    return None

def infer(question,choices):
    try:
        q=clean(question)
        intro=re.fullmatch(rf"(?:the (?:people|students|runners|contestants|items) )?({NAMES}) (?:sit|are seated|stand|are arranged|are placed|finish|are ranked|compete) (?:in (?:a|one) (?:row|line)|in a race with no ties|in distinct positions|in a distinct order|in order from first to last|in a line from left to right|in distinct places)\s*[.;:]\s*(.+)",q)
        if not intro:return None
        names=_names(intro[1]);body=intro[2]
        m=re.fullmatch(r"(.+)[.;]\s*((?:which|what|who|how many) .+)",body)
        if not m:return None
        raw,target=m.groups();cs=[x.strip() for x in re.split(r"[.;]|,\s+(?:and\s+)?",raw) if x.strip()]
        if not 1<=len(cs)<=35:return None
        conditions=[_clause(s,names) for s in cs]
        if any(c is None for c in conditions):return None
        states=[]
        for order in permutations(names):
            v={x:i for i,x in enumerate(order)}
            if all(c(v) for c in conditions):states.append(v)
        if not states:return None
        rule="ordered_models";trace=f"all {len(states)} admissible distinct-position orders satisfy every parsed source constraint"
        if target in ("how many orders are possible","how many arrangements are possible","how many valid orders are there","how many valid arrangements are there"):
            return result(rule+"_count",trace,len(states),choices)
        m=re.fullmatch(rf"(?:what is (?:the )?(?:position|rank) of|what position does|what rank does) ({NAME})(?: occupy| have)?",target)
        if m and m[1] in names:
            vals={v[m[1]]+1 for v in states}
            if len(vals)!=1:return None
            r=vals.pop()
            hits=[]
            for i,c in enumerate(choices):
                try:
                    if _index(clean(c),len(names))+1==r:hits.append(i)
                except ValueError:pass
            return (hits[0],rule+"_fixed_rank",trace,str(r)) if len(hits)==1 else None
        m=re.fullmatch(r"who (?:is|must be|sits|finishes|stands) (?:in )?(?:the )?(first|second|third|fourth|fifth|sixth|seventh|eighth|last|position [1-8])(?: position| place)?",target)
        if m:
            p=_index(m[1],len(names))
            possible={k for v in states for k,x in v.items() if x==p}
            if len(possible)!=1:return None
            name=possible.pop();hits=[i for i,c in enumerate(choices) if clean(c)==name]
            return (hits[0],rule+"_fixed_person",trace,name) if len(hits)==1 else None
        modals={"must be true":all,"is necessarily true":all,"could be true":any,"is possible":any,"cannot be true":lambda xs:not any(xs),"must be false":lambda xs:not any(xs)}
        m=re.fullmatch(r"which (?:of the following )?(?:statements|statement|conditions|condition|arrangements|arrangement|orders|order) (must be true|is necessarily true|could be true|is possible|cannot be true|must be false)",target)
        if not m:return None
        hits=[]
        for i,c in enumerate(choices):
            raw=clean(c);cond=_clause(raw,names)
            if cond is None:
                order=tuple(x.strip() for x in re.split(r"\s*[,>-]\s*|\s+then\s+",raw))
                if len(order)!=len(names) or set(order)!=set(names):return None
                cond=lambda v:all(v[x]==j for j,x in enumerate(order))
            if modals[m[1]](cond(v) for v in states):hits.append(i)
        return (hits[0],rule+"_"+m[1].replace(" ","_"),trace,clean(choices[hits[0]])) if len(hits)==1 else None
    except (ValueError,OverflowError):return None
