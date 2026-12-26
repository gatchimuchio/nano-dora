# SPDX-License-Identifier: Apache-2.0
"""Named numeric records with exact units, comparison and projections."""
import re
from mmlu_model_support import clean,number,result,NUM
from fractions import Fraction as F
N=r"[a-z][a-z0-9-]{0,30}"
FIELD=r"[a-z][a-z0-9 -]{0,35}"
UNITS={"kg":("mass",1000),"g":("mass",1),"mg":("mass",F(1,1000)),"m":("length",1),"cm":("length",F(1,100)),"mm":("length",F(1,1000)),"km":("length",1000),"l":("volume",1),"ml":("volume",F(1,1000)),"s":("time",1),"sec":("time",1),"minutes":("time",60),"min":("time",60),"hours":("time",3600),"h":("time",3600),"usd":("currency",1),"dollars":("currency",1),"%":("rate",F(1,100))}
def row(s):
    m=re.fullmatch(rf"({N})(?:'s)? ({FIELD}) (?:is|was|equals) (\$\s*)?({NUM})(?:\s*([a-z%]+))?",s)
    if not m:return None
    n,f,c,x,u=m.groups()
    if c and u not in (None,"usd","dollars"):return None
    if c:u="usd"
    if u is not None and u not in UNITS:return None
    d,k=UNITS.get(u,("scalar",1));return n,f,d,number(x)*k
def infer(q,choices):
    q=clean(q)
    if len(q)>1400:return None
    m=re.fullmatch(r"(.+)[.;]\s*(.+)",q)
    if not m:return None
    raw=re.sub(r"^(?:data|observations|given|records|measurements|facts):?\s+","",m[1]);target=m[2]
    try:rows=[row(x) for x in re.split(r"\s*;\s*|\.\s+",raw)]
    except (ValueError,ArithmeticError):return None
    if None in rows or not 2<=len(rows)<=30:return None
    data={}
    for n,f,d,x in rows:
        if (n,f) in data:return None
        data[n,f]=(d,x)
    m=re.fullmatch(rf"(?:which(?: of the following)?|who|what)(?: of these)? (?:has|had) (?:the )?(highest|lowest|largest|smallest|greatest|least) ({FIELD})",target)
    if m:
        f=m[2];vals={n:(d,x) for (n,field),(d,x) in data.items() if f==field}
        ns=tuple(clean(c) for c in choices)
        if any(n not in vals for n in ns) or len({d for d,x in vals.values()})!=1:return None
        v=(max if m[1] in ("highest","largest","greatest") else min)(x for d,x in vals.values())
        winners=[n for n,(d,x) in vals.items() if x==v]
        if len(winners)==1 and ns.count(winners[0])==1:return ns.index(winners[0]),"r30_typed_record_extreme",repr(sorted(vals.items())),winners[0]
    m=re.fullmatch(rf"(?:what is|calculate|find) (?:the )?(difference|sum|ratio) (?:in|of) ({FIELD}) (?:between|for|of) ({N}) and ({N})(?: in ([a-z]+))?",target)
    if m:
        op,f,a,b,u=m.groups()
        if a==b or (a,f) not in data or (b,f) not in data:return None
        d,x=data[a,f];e,y=data[b,f]
        if d!=e:return None
        if op=="ratio":
            if u or not y:return None
            return result("r30_typed_record_ratio",f"{x}/{y} on {d}",x/y,choices)
        v=abs(x-y) if op=="difference" else x+y
        if u:
            if u not in UNITS or UNITS[u][0]!=d:return None
            v/=UNITS[u][1]
        elif d!="scalar":return None
        return result("r30_typed_record_arithmetic",f"{op} of {x}, {y} on {d}",v,choices,units=(u,) if u else ())
    return None
