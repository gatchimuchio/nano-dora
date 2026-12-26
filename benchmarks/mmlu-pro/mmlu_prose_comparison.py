# SPDX-License-Identifier: Apache-2.0
"""Typed natural comparative reasoning without assuming a total order."""
import re
from collections import defaultdict,deque
from mmlu_model_support import clean

# Same-axis comparatives only; direction and strictness remain explicit.
_AXES={
 "taller":("height",1),"shorter":("height",-1),"older":("age",1),"younger":("age",-1),
 "faster":("speed",1),"slower":("speed",-1),"heavier":("weight",1),"lighter":("weight",-1),
 "warmer":("temperature",1),"colder":("temperature",-1),"hotter":("temperature",1),
 "larger":("size",1),"smaller":("size",-1),"bigger":("size",1),"longer":("length",1),
 "more expensive":("price",1),"less expensive":("price",-1),
 "farther":("distance",1),"closer":("distance",-1),
}
_EQUAL={"tall":"height","old":"age","fast":"speed","heavy":"weight","warm":"temperature","hot":"temperature","large":"size","long":"length","expensive":"price","far":"distance"}
_EXTREME={"tallest":("height",1),"shortest":("height",-1),"oldest":("age",1),"youngest":("age",-1),
 "fastest":("speed",1),"slowest":("speed",-1),"heaviest":("weight",1),"lightest":("weight",-1),
 "warmest":("temperature",1),"hottest":("temperature",1),"coldest":("temperature",-1),
 "largest":("size",1),"smallest":("size",-1),"longest":("length",1),
 "most expensive":("price",1),"least expensive":("price",-1),"farthest":("distance",1),"closest":("distance",-1)}
_N=r"[a-z][a-z0-9-]{0,28}"
_C="|".join(sorted(_AXES,key=len,reverse=True))
_E="|".join(sorted(_EQUAL,key=len,reverse=True))
_X="|".join(sorted(_EXTREME,key=len,reverse=True))
def parse(s):
    m=re.fullmatch(rf"({_N}) is (not )?({_C}) than ({_N})",s)
    if m:
        a,neg,v,b=m.groups();axis,d=_AXES[v]
        if d<0:a,b=b,a
        if neg:a,b=b,a
        return axis,a,b,not bool(neg)
    m=re.fullmatch(rf"({_N}) is as ({_E}) as ({_N})",s)
    if m:return _EQUAL[m[2]],m[1],m[3],None
    m=re.fullmatch(rf"({_N}) and ({_N}) are equally ({_E})",s)
    if m:return _EQUAL[m[3]],m[1],m[2],None
    return None

def closure(rows,names):
    # reach[(a,b)] = 0/1 represents a>=b or a>b; strict witness
    # dominates a non-strict witness. A strict self-cycle is impossible.
    reach={(x,x):0 for x in names}
    for _,a,b,strict in rows:
        key=(a,b);reach[key]=max(reach.get(key,-1),int(bool(strict)))
        if strict is None:reach[b,a]=max(reach.get((b,a),-1),0)
    for k in names:
        for a in names:
            if (a,k) not in reach:continue
            for b in names:
                if (k,b) in reach:
                    reach[a,b]=max(reach.get((a,b),-1),reach[a,k],reach[k,b])
    if any(reach[x,x] for x in names):return None
    return reach

def infer(question,choices):
    q=clean(question)
    m=re.fullmatch(r"(.+)[.;]\s*(.+)",q)
    if not m:return None
    raw,target=m.groups();raw=re.sub(r"^(?:facts|conditions|given|suppose|assume):?\s+","",raw)
    cs=tuple(parse(s) for s in re.split(r"\s*[.;]\s*|,\s+(?:and )?",raw))
    if not 2<=len(cs)<=24 or None in cs or len({r[0] for r in cs})!=1:return None
    axis=cs[0][0];names=sorted({n for _,a,b,_ in cs for n in (a,b)})
    if len(names)>18:return None
    reach=closure(cs,names)
    if reach is None:return None
    m=re.fullmatch(rf"(?:who|which(?: of the following)?)(?: (?:person|item|object|entity|runner|vehicle))? is (?:the )?({_X})",target)
    if m:
        a,d=_EXTREME[m[1]]
        if a!=axis:return None
        opts=tuple(clean(c) for c in choices)
        if len(set(opts))!=len(opts) or any(x not in names for x in opts):return None
        winners=[x for x in names if all(reach.get((x,y) if d>0 else (y,x),-1)==1 for y in names if y!=x)]
        if len(winners)==1 and winners[0] in opts:
            return opts.index(winners[0]),"prose_comparison_extreme",f"strict inequalities on {axis}, transitive closure",winners[0]
    if re.fullmatch(r"which(?: of the following)?(?: statement| conclusion)? (?:must be true|is necessarily true|follows logically)",target):
        hits=[]
        for i,c in enumerate(choices):
            r=parse(clean(c))
            if not r or r[0]!=axis or any(n not in names for n in r[1:3]):return None
            _,a,b,strict=r
            if strict is None:valid=reach.get((a,b),-1)==0 and reach.get((b,a),-1)==0
            elif strict:valid=reach.get((a,b),-1)==1
            else:valid=(a,b) in reach
            if valid:hits.append(i)
        if len(hits)==1:return hits[0],"prose_comparison_entailment",f"explicit {axis} order closure",clean(choices[hits[0]])
    return None
