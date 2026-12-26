# SPDX-License-Identifier: Apache-2.0
"""Finite functional-dependency closure, superkeys, lossless binary decompositions."""
from itertools import combinations
import re
from mmlu_model_support import clean,result

def attributes(raw):
    if re.fullmatch(r"[a-z]{1,14}",raw):xs=tuple(raw)
    elif re.fullmatch(r"[a-z][a-z0-9_]*(?:\s*[, ]\s*[a-z][a-z0-9_]*){0,13}",raw):xs=tuple(re.split(r"\s*[, ]\s*",raw))
    else:raise ValueError("attributes")
    if len(set(xs))!=len(xs):raise ValueError("duplicate attributes")
    return frozenset(xs)

def _closure(x,fds):
    x=set(x);changed=True
    while changed:
        changed=False
        for a,b in fds:
            if a<=x and not b<=x:x.update(b);changed=True
    return frozenset(x)

def infer(question,choices):
    q=clean(question)
    m=re.fullmatch(r"relational schema(?: model)?:\s*attributes\s*[:=]\s*\{([^{}]+)\};\s*functional dependencies\s*[:=]\s*\[([^\[\]]+)\]\s*[.;]\s*(.+)",q)
    if not m:return None
    try:
        U=attributes(m[1]);fds=[]
        for d in re.split(r"\s*;\s*",m[2]):
            fd=re.fullmatch(r"\{([^{}]+)\}\s*(?:->|→)\s*\{([^{}]+)\}",d)
            if not fd:return None
            a,b=map(attributes,fd.groups())
            if not a|b<=U:return None
            fds.append((a,b))
        if len(fds)>50:return None
        t=m[3]
        if a:=re.fullmatch(r"(?:find|calculate|what is) (?:the )?(?:attribute )?closure of \{([^{}]+)\}",t):
            x=attributes(a[1])
            if not x<=U:return None
            want=_closure(x,fds)
            hits=[]
            for i,c in enumerate(choices):
                try:
                    if attributes(clean(c).strip("{}"))==want:hits.append(i)
                except ValueError:continue
            return (hits[0],"relational_attribute_closure","iterate functional dependency implications until fixed point",str(sorted(want))) if len(hits)==1 else None
        if a:=re.fullmatch(r"is \{([^{}]+)\} a (superkey|candidate key)",t):
            x=attributes(a[1]);v=_closure(x,fds)==U if x<=U else False
            if v and a[2]=="candidate key":v=all(_closure(x-{k},fds)!=U for k in x)
            hits=[i for i,c in enumerate(choices) if clean(c) in (("yes","true") if v else ("no","false"))]
            return (hits[0],"relational_key_check","key iff closure covers U; candidate iff inclusion minimal",str(v)) if len(hits)==1 else None
        if t in ("find candidate key count","how many candidate keys","what is the number of candidate keys","find the number of superkeys","how many superkeys"):
            if len(U)>12:return None
            keys=[];count=0
            for n in range(1,len(U)+1):
                for raw in combinations(sorted(U),n):
                    x=frozenset(raw)
                    if any(k<=x for k in keys):
                        count+=1;continue
                    if _closure(x,fds)==U:
                        count+=1;keys.append(x)
            v=count if "superkeys" in t else len(keys)
            return result("relational_key_enumeration","enumerate all attribute subsets and closure, retaining minimal superkeys",v,choices)
        if a:=re.fullmatch(r"is the binary decomposition into \{([^{}]+)\} and \{([^{}]+)\} lossless",t):
            a,b=map(attributes,a.groups())
            if a|b!=U:return None
            x=_closure(a&b,fds);v=a<=x or b<=x
            hits=[i for i,c in enumerate(choices) if clean(c) in (("yes","true") if v else ("no","false"))]
            return (hits[0],"relational_lossless_join","binary FD-based decomposition lossless iff intersection determines a component",str(v)) if len(hits)==1 else None
        if t in ("which of the following is a candidate key","which is a candidate key","which is a superkey"):
            hits=[]
            for i,c in enumerate(choices):
                try:x=attributes(clean(c).strip("{}"))
                except ValueError:continue
                if not x<=U or _closure(x,fds)!=U:continue
                if "candidate" not in t or all(_closure(x-{k},fds)!=U for k in x):hits.append(i)
            return (hits[0],"relational_key_selection","calculate closure and minimality independently for each candidate",str(hits[0])) if len(hits)==1 else None
    except (ValueError,IndexError,OverflowError):return None
