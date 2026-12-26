# SPDX-License-Identifier: Apache-2.0
"""Bounded computation of grammar nullable/FIRST/FOLLOW sets."""
import re

def closure(prods,nonterms,start):
    nullable=set();first={x:set() for x in nonterms}
    changed=True
    while changed:
        old=(set(nullable),{x:set(t) for x,t in first.items()})
        for lhs,rhs in prods:
            for sym in rhs:
                if sym in nonterms:
                    first[lhs].update(first[sym])
                    if sym not in nullable:break
                else:first[lhs].add(sym);break
            else:nullable.add(lhs)
        changed=old!=(nullable,first)
    follow={x:set() for x in nonterms};follow[start].add("$")
    changed=True
    while changed:
        old={x:set(t) for x,t in follow.items()}
        for lhs,rhs in prods:
            tail=set(follow[lhs])
            for sym in reversed(rhs):
                if sym in nonterms:
                    follow[sym].update(tail)
                    tail=(tail|first[sym]) if sym in nullable else set(first[sym])
                else:tail={sym}
        changed=old!=follow
    return nullable,first,follow

def infer(question,choices):
    if not isinstance(question,str) or len(question)>3000 or not 2<=len(choices)<=26 or any(not isinstance(c,str) for c in choices):return None
    # Upper/lower case is significant in grammar notation, so normalize only
    # English scaffolding and preserve the token identities in the raw text.
    q=" ".join(question.strip().rstrip("?.").split())
    m=re.fullmatch(r"(?:context-free grammar|grammar) with start symbol ([A-Z][A-Z0-9_]{0,7}) and productions (.+)\. (?:Find|find|Compute|compute) (?:the )?(nullable set|FIRST set of [A-Z][A-Z0-9_]{0,7}|FOLLOW set of [A-Z][A-Z0-9_]{0,7})",q,re.IGNORECASE)
    if not m:return None
    start,raw,target=m.groups()
    chunks=[c.strip() for c in raw.split(";")]
    if not 1<=len(chunks)<=30:return None
    prods=[];nonterms=set()
    var=r"[A-Z][A-Z0-9_]{0,7}";token=r"(?:[A-Z][A-Z0-9_]{0,7}|[a-z][a-z0-9_]{0,7})"
    for chunk in chunks:
        mt=re.fullmatch(rf"({var})\s*(?:->|→)\s*(.+)",chunk)
        if not mt:return None
        lhs,rhs=mt.groups();nonterms.add(lhs)
        for alt in rhs.split("|"):
            alt=alt.strip()
            if alt in ("epsilon","ε"):r=()
            elif re.fullmatch(rf"{token}(?: {token})*",alt):r=tuple(alt.split())
            else:return None
            prods.append((lhs,r))
    if start not in nonterms or len(prods)>100 or any(t[0].isupper() and t not in nonterms for _,r in prods for t in r):return None
    nullable,first,follow=closure(prods,nonterms,start)
    tparts=target.split();kind=tparts[0].lower()
    if kind=="nullable":ans=nullable
    else:
        symbol=tparts[-1]
        if symbol not in nonterms:return None
        ans=set((first if kind=="first" else follow)[symbol])
        if kind=="first" and symbol in nullable:ans.add("epsilon")
    hits=[]
    for i,c in enumerate(choices):
        c=c.strip()
        if not (c.startswith("{") and c.endswith("}")):continue
        ss=tuple(x.strip().replace("ε","epsilon") for x in c[1:-1].split(",") if x.strip())
        if len(ss)==len(set(ss)) and set(ss)==ans:hits.append(i)
    if len(hits)==1:return hits[0],"r30_grammar_"+kind,"fixed-point nullable, FIRST and FOLLOW propagation on specified productions",str(sorted(ans))
