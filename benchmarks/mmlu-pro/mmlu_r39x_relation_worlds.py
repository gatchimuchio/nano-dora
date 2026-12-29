# SPDX-License-Identifier: Apache-2.0
"""Finite binary-relation entailment under explicitly partial information.

A missing edge is not false. Enumerate admissible finite structures satisfying
every stated fact and axiom; a necessity is established by exhausting the
countermodels. The declared domain is closed, but its relation is open.
"""
import re
from itertools import product
from mmlu_model_support import clean,result
N=r"[a-z][a-z0-9_]{0,14}"
AXIOMS=("reflexive","irreflexive","symmetric","antisymmetric","asymmetric","transitive","total","serial")

def _names(s):
    ns=tuple(x.strip() for x in s.split(","))
    if not 1<=len(ns)<=6 or len(set(ns))!=len(ns) or any(not re.fullmatch(N,x) for x in ns):
        raise ValueError("domain")
    return ns

def _pairs(s,ns):
    s=s.strip()
    if not s:return frozenset()
    # Pair tokens are explicit; there is no accepting unconsumed material.
    row=re.fullmatch(rf"\s*{N}\s*->\s*{N}(?:\s*,\s*{N}\s*->\s*{N})*\s*",s)
    if row is None:raise ValueError("edge notation")
    pairs=tuple(tuple(y.strip() for y in x.split("->")) for x in s.split(","))
    if len(pairs)!=len(set(pairs)) or any(not set(x)<=set(ns) for x in pairs):raise ValueError("edge")
    return frozenset(pairs)

def _has_axiom(ns,es,kind):
    if kind=="reflexive":return all((x,x) in es for x in ns)
    if kind=="irreflexive":return all((x,x) not in es for x in ns)
    if kind=="symmetric":return all((y,x) in es for x,y in es)
    if kind=="antisymmetric":return all(x==y or (y,x) not in es for x,y in es)
    if kind=="asymmetric":return all((y,x) not in es for x,y in es)
    if kind=="transitive":
        neighbors={x:{v for u,v in es if u==x} for x in ns}
        return all(neighbors[y]<=neighbors[x] for x,y in es)
    if kind=="total":return all(x==y or (x,y) in es or (y,x) in es for x in ns for y in ns)
    if kind=="serial":return all(any((x,y) in es for y in ns) for x in ns)
    raise ValueError("axiom")

def worlds(ns,pos,neg,axioms):
    if pos&neg:raise ValueError("contradiction")
    if any(k not in AXIOMS for k in axioms) or len(set(axioms))!=len(axioms):raise ValueError("axioms")
    # Propagate only logically necessary diagonal and mirror facts. The
    # subsequent exhaustive search checks every axiom again independently.
    pos=set(pos);neg=set(neg)
    if "reflexive" in axioms:pos.update((x,x) for x in ns)
    if "irreflexive" in axioms or "asymmetric" in axioms:neg.update((x,x) for x in ns)
    if "symmetric" in axioms:
        pos.update((y,x) for x,y in tuple(pos))
        neg.update((y,x) for x,y in tuple(neg))
    if "antisymmetric" in axioms or "asymmetric" in axioms:
        neg.update((y,x) for x,y in pos if x!=y)
    if "transitive" in axioms:
        while True:
            new={(x,z) for x,y in pos for a,z in pos if a==y}-pos
            if not new:break
            pos.update(new)
    if pos&neg:return
    missing=tuple((x,y) for x in ns for y in ns if (x,y) not in pos and (x,y) not in neg)
    if len(missing)>16:raise ValueError("finite countermodel budget")
    for values in product((False,True),repeat=len(missing)):
        es=pos|{p for p,on in zip(missing,values) if on}
        if all(_has_axiom(ns,es,k) for k in axioms):
            yield es

def _path(es,a,b):
    # Positive-length path; a zero-length path is not presumed.
    seen=set();stack=[y for x,y in es if x==a]
    while stack:
        x=stack.pop()
        if x==b:return True
        if x not in seen:
            seen.add(x);stack.extend(y for p,y in es if p==x and y not in seen)
    return False

def _predicate(raw,ns,r):
    s=clean(raw);rel=re.escape(r)
    if m:=re.fullmatch(rf"(not )?{rel}\(\s*({N})\s*,\s*({N})\s*\)",s):
        if not {m[2],m[3]}<=set(ns):return None
        a,b=m[2],m[3];neg=bool(m[1])
        return lambda es:((a,b) in es)!=neg
    if m:=re.fullmatch(rf"{rel} is (not )?({'|'.join(AXIOMS)})",s):
        neg=bool(m[1]);kind=m[2];return lambda es:_has_axiom(ns,es,kind)!=neg
    if m:=re.fullmatch(rf"({N}) (does not reach|reaches) ({N}) (?:by|through) {rel}",s):
        if not {m[1],m[3]}<=set(ns):return None
        a,b=m[1],m[3];neg=m[2]=="does not reach"
        return lambda es:_path(es,a,b)!=neg
    if m:=re.fullmatch(rf"({N}) has (exactly|at least|at most) ([0-9]+) (successors?|predecessors?) (?:in|under) {rel}",s):
        if m[1] not in ns or len(m[3])>3:return None
        a,op,n,d=m[1],m[2],int(m[3]),int(m[4].startswith("predecessor"))
        def check(es):
            k=sum(x[d]==a for x in es)
            return k==n if op=="exactly" else k>=n if op=="at least" else k<=n
        return check
    if m:=re.fullmatch(rf"(every|some|no) (?:object|element) has (?:a|at least one) (successor|predecessor) (?:in|under) {rel}",s):
        d=int(m[2]=="predecessor");mode=m[1]
        def check(es):
            count=len({edge[d] for edge in es})
            return count==len(ns) if mode=="every" else count>0 if mode=="some" else count==0
        return check
    if m:=re.fullmatch(rf"{rel} has (exactly|at least|at most) ([0-9]+) (?:ordered )?pairs",s):
        op=m[1]
        if len(m[2])>3:return None
        n=int(m[2])
        return lambda es:len(es)==n if op=="exactly" else len(es)>=n if op=="at least" else len(es)<=n
    return None

def infer(question,choices):
    if not isinstance(question,str) or len(question)>3000 or not 2<=len(choices)<=26 or any(not isinstance(c,str) or len(c)>500 for c in choices):return None
    q=clean(question)
    m=re.fullmatch(rf"partial relation model: domain=\{{([^{{}}]+)\}}; relation=({N}); required=\{{([^{{}}]*)\}}; forbidden=\{{([^{{}}]*)\}}; axioms=\{{([^{{}}]*)\}}\. (.+)",q)
    if m is None:return None
    try:
        ns=_names(m[1]);r=m[2];pos=_pairs(m[3],ns);neg=_pairs(m[4],ns)
        ax=tuple(x.strip() for x in m[5].split(",")) if m[5].strip() else ()
        request=m[6]
        match=re.fullmatch(r"which(?: of the following)?(?: statement| conclusion)? (must be true|must be false|could be true|could be false)",request)
        cardinal=re.fullmatch(rf"what is the (minimum|maximum|exact) (?:possible )?number of (?:ordered )?pairs in {r}",request)
        if match:
            preds=tuple(_predicate(c,ns,r) for c in choices)
            if any(p is None for p in preds):return None
            outcomes=[set() for _ in preds];count=0
            for es in worlds(ns,pos,neg,ax):
                count+=1
                for s,p in zip(outcomes,preds):s.add(p(es))
            if not count:return None
            mode=match[1]
            target=True if mode.endswith("true") else False
            hits=[i for i,vals in enumerate(outcomes) if (vals=={target} if mode.startswith("must") else target in vals)]
            if len(hits)!=1:return None
            return hits[0],"r39_partial_relation_entailment",f"all {count} finite admissible structures; open-world edge completion; {mode}",clean(choices[hits[0]])
        if cardinal:
            found=set(map(len,worlds(ns,pos,neg,ax)))
            if not found or cardinal[1]=="exact" and len(found)!=1:return None
            v=max(found) if cardinal[1]=="maximum" else min(found)
            return result("r39_partial_relation_"+cardinal[1],f"exhaustive constrained relation cardinalities={sorted(found)}",v,choices)
    except (ValueError,TypeError,ArithmeticError,IndexError):return None
    return None
