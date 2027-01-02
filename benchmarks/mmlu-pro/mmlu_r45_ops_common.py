# SPDX-License-Identifier: Apache-2.0
"""Strict finite problem boundary and candidate-independent proof binding."""
from fractions import Fraction
import re
from collections import deque

def norm(s):
    if not isinstance(s,str): raise ValueError("text required")
    return " ".join(s.strip().casefold().replace("−","-").split())

def symbol(s):
    s=norm(s)
    if not re.fullmatch(r"[a-z][a-z0-9_]{0,23}",s):
        raise ValueError("unambiguous vertex/variable symbol required")
    return s

def number(s):
    s=norm(s)
    if re.fullmatch(r"[+-]?(?:\d{1,10}(?:\.\d{1,9})?|\.\d{1,9})",s):
        return Fraction(s)
    if m:=re.fullmatch(r"([+-]?\d{1,12})\s*/\s*([1-9]\d{0,11})",s):
        return Fraction(int(m[1]),int(m[2]))
    raise ValueError("bounded exact rational required")

def integer(s):
    n=number(s)
    if n.denominator!=1: raise ValueError("integer required")
    return int(n)

def distinct_names(s, *, empty=False, limit=40):
    s=norm(s)
    if s in ("none","empty","{}","[]","∅"):
        if empty:return ()
        raise ValueError("empty declaration")
    if s.startswith("{") and s.endswith("}"): s=s[1:-1].strip()
    if not s:
        if empty:return ()
        raise ValueError("empty declaration")
    s=re.sub(r",?\s+and\s+",",",s)
    a=tuple(symbol(x) for x in s.split(","))
    if len(a)>limit or len(set(a))!=len(a):
        raise ValueError("bounded distinct names required")
    return a

def pair_set(s, *, empty=True, limit=900):
    s=norm(s).strip()
    if s in ("none","empty","{}","[]","∅"):
        if empty:return frozenset()
        raise ValueError("no pairs")
    if s.startswith("{") and s.endswith("}"): s=s[1:-1].strip()
    if not s: return frozenset() if empty else _error()
    pattern=r"\(([a-z][a-z0-9_]{0,23})\s*,\s*([a-z][a-z0-9_]{0,23})\)"
    if not re.fullmatch(pattern+r"(?:\s*,\s*"+pattern+r")*",s):
        raise ValueError("complete ordered pairs required")
    a=tuple((symbol(x),symbol(y)) for x,y in re.findall(pattern,s))
    if len(a)>limit or len(set(a))!=len(a):raise ValueError("duplicate or too many pairs")
    return frozenset(a)

def numbers(s, limit=120):
    s=norm(s).strip()
    if s.startswith("[") and s.endswith("]"): s=s[1:-1]
    if not s: return ()
    a=tuple(number(t) for t in s.split(","))
    if not 1<=len(a)<=limit: raise ValueError("bounded numeric list required")
    return a

def intlist(s, limit=120):
    a=numbers(s,limit)
    if any(x.denominator!=1 for x in a):raise ValueError("integer list required")
    return tuple(int(x) for x in a)

def split(question):
    if not isinstance(question,str) or not 10<=len(question)<=16000 or not question.strip().endswith("?"):
        raise ValueError("bounded complete question required")
    # Periods in decimals are not statement delimiters.
    parts=tuple(norm(s) for s in re.split(r"(?:[.;](?=\s)|\n+)",question.strip()[:-1]) if s.strip())
    if not 2<=len(parts)<=80 or any(len(p)>10000 for p in parts):
        raise ValueError("invalid finite observation inventory")
    p=list(parts); p[-1]=p[-1].rstrip("?")
    return tuple(p[:-1]),p[-1]

def _error():raise ValueError("unavailable")

def boolean(s):
    s=norm(s)
    if s in ("yes","true"):return True
    if s in ("no","false"):return False
    raise ValueError("boolean candidate required")

def number_matrix(s):
    s=norm(s)
    # accepts [[a,b],[c,d]], [a,b]/[c,d], [a,b]; [c,d] as choice only
    if s.startswith("[[") and s.endswith("]]"):
        rows=re.split(r"\]\s*,\s*\[",s[2:-2])
    else:
        rows=re.split(r"\s*/\s*(?=\[)|\s*;\s*",s)
        rows=[r[1:-1] if r.startswith("[") and r.endswith("]") else r for r in rows]
    a=tuple(numbers(r,20) for r in rows)
    if not 1<=len(a)<=20 or not a[0] or any(len(r)!=len(a[0]) for r in a):
        raise ValueError("rectangular bounded matrix required")
    return a

def text(s):
    s=norm(s)
    if not 1<=len(s)<=200:raise ValueError("text answer required")
    return s

def percentage(s):
    s=norm(s)
    return number(re.sub(r"\s*(?:%|percent)$","",s))

def ratio(s):
    s=norm(s)
    if m:=re.fullmatch(r"(.+?)\s*:\s*(.+)",s):return number(m[1])/number(m[2])
    return number(s)

DECODERS={"percentage":percentage,"ratio":ratio,"number":number,"bool":boolean,"symbol":symbol,"set":lambda s:frozenset(distinct_names(s,empty=True)),
          "pairs":pair_set,"symbols":distinct_names,"numeric_list":numbers,"matrix":number_matrix,"text":text}

def answer(rule,value,kind,trace):
    return rule,value,kind,trace

def bind(proof,choices,*,numeric_only=False):
    if proof is None or not isinstance(choices,(list,tuple)) or not 2<=len(choices)<=26:return None
    if any(not isinstance(x,str) or not 1<=len(x)<=1500 for x in choices):return None
    if len({norm(x) for x in choices})!=len(choices):return None
    rule,value,kind,trace=proof
    if numeric_only and kind not in ("number","percentage","ratio"):return None
    dec=DECODERS[kind]; hits=[]
    # Malformed distractors cannot contribute evidence, but do not suppress
    # a well-typed unique answer. Duplicate semantic answers always reject.
    for i,x in enumerate(choices):
        try:
            if dec(x)==value:hits.append(i)
        except (ValueError,TypeError,ArithmeticError):continue
    if len(hits)!=1:return None
    v=repr(tuple(sorted(value))) if isinstance(value,frozenset) else str(value)
    return hits[0],"r45_"+rule,trace+"; operation="+rule,v

def safe_infer(reader,question,choices,*,numeric_only=False):
    try:
        parts,q=split(question); proof=reader(parts,q)
        a=bind(proof,choices,numeric_only=numeric_only)
        if a is None:return None
        b=bind(proof,tuple(reversed(choices)),numeric_only=numeric_only)
        if b!=(len(choices)-1-a[0],*a[1:]):return None
        return a
    except (ValueError,ArithmeticError,TypeError,IndexError,KeyError,RecursionError,StopIteration,re.error):return None

def unique_max(values):
    if not values:return _error()
    m=max(values.values());a=[x for x,v in values.items() if v==m]
    if len(a)!=1:return _error()
    return a[0]

def unique_min(values):
    if not values:return _error()
    m=min(values.values());a=[x for x,v in values.items() if v==m]
    if len(a)!=1:return _error()
    return a[0]

def bfs(adj,start):
    dist={start:0};q=deque([start])
    while q:
        a=q.popleft()
        for b in sorted(adj[a]):
            if b not in dist:
                dist[b]=dist[a]+1;q.append(b)
    return dist
