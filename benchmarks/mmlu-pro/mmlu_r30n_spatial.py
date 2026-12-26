# SPDX-License-Identifier: Apache-2.0
"""Two-dimensional relative position, exact cardinal displacements and closure."""
from collections import defaultdict
import re
from mmlu_model_support import clean,number,result,NUM
N=r"[a-z][a-z0-9-]{0,30}"
DIR={"north":(0,1),"south":(0,-1),"east":(1,0),"west":(-1,0),"northeast":(1,1),"northwest":(-1,1),"southeast":(1,-1),"southwest":(-1,-1)}
D="|".join(sorted(DIR,key=len,reverse=True))
def parse(s):
    m=re.fullmatch(rf"({N}) is ({NUM}) (?:units?|meters?|metres?) (north|south|east|west) of ({N})",s)
    if not m:return None
    a,k,d,b=m.groups();k=number(k)
    if k<0 or a==b:return None
    x,y=DIR[d];return a,b,k*x,k*y
def infer(q,choices):
    q=clean(q)
    if len(q)>1300:return None
    m=re.fullmatch(r"(.+)[.;]\s*(.+)",q)
    if not m:return None
    raw=re.sub(r"^(?:positions|facts|given|assume):?\s+","",m[1]);target=m[2]
    try:rows=[parse(x) for x in re.split(r"\s*[.;]\s*",raw)]
    except (ValueError,ArithmeticError):return None
    if None in rows or not 1<=len(rows)<=30:return None
    # Require identical stated units throughout, not implicit scale conversion.
    units=set(re.findall(r"\b(?:units?|meters?|metres?)\b",raw))
    units={"meters" if x.startswith(("meter","metre")) else "units" for x in units}
    if len(units)!=1:return None
    es=defaultdict(list)
    for a,b,x,y in rows:es[b].append((a,x,y));es[a].append((b,-x,-y))
    points={};groups={}
    for root in sorted(es):
        if root in points:continue
        points[root]=(0,0);groups[root]=root;queue=[root]
        for a in queue:
            for b,x,y in es[a]:
                p=(points[a][0]+x,points[a][1]+y)
                if b in points:
                    if points[b]!=p:return None
                else:points[b]=p;groups[b]=root;queue.append(b)
    m=re.fullmatch(rf"(?:in which direction is|which direction is) ({N}) (?:from|relative to) ({N})",target)
    if m:
        a,b=m.groups()
        if a not in points or b not in points or groups[a]!=groups[b]:return None
        x,y=(p-r for p,r in zip(points[a],points[b]));sgn=lambda v:(v>0)-(v<0)
        # Only exact cardinal or 45-degree directions are unambiguous.
        if not x and not y or x and y and abs(x)!=abs(y):return None
        d=next(k for k,v in DIR.items() if v==(sgn(x),sgn(y)))
        hits=[i for i,c in enumerate(choices) if clean(c).replace("-","")==d]
        if len(hits)==1:return hits[0],"r30_spatial_direction",f"{a}-{b}=({x},{y})",d
    elif m:=re.fullmatch(rf"what is the (straight-line|euclidean|manhattan) distance between ({N}) and ({N})",target):
        mode,a,b=m.groups()
        if a not in points or b not in points or groups[a]!=groups[b]:return None
        x,y=(p-r for p,r in zip(points[a],points[b]));v=abs(x)+abs(y) if mode=="manhattan" else float(x*x+y*y)**0.5
        return result("r30_spatial_distance",f"{mode} displacement ({x},{y})",v,choices,units=tuple(units))
    return None
