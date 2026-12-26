# SPDX-License-Identifier: Apache-2.0
"""Shared bounded matrix and labelled-section reading for independent models."""
from fractions import Fraction
import math
import re
from .finite_science_units import Value, unit, quantity, match

_NUMBER = r"[+-]?(?:\d+(?:\.\d*)?|\.\d+)(?:[eE][+-]?\d+)?"
_ASK = re.compile(r"\b(?:find|calculate|determine|compute|what is|what are)\s+", re.I)


def sections(question, headings, required, optional=(), *, maxlen=8000):
    """Exact section names in any order; no unhandled text or duplicate fields."""
    q=" ".join(question.strip().split())
    if not (0 < len(q) <= maxlen):
        return None
    source=r"^(?:(?:in|for|consider|given)\s+)?(?:(?:an?|the)\s+)?(?:"+ "|".join(
        re.escape(x) for x in sorted(headings,key=len,reverse=True))+r")(?=\s|[:,])\s*(?:(?:with|has)\s+)?[:,]?\s*"
    h=re.match(source,q,re.I)
    if not h:return None
    ask=list(_ASK.finditer(q))
    if len(ask)!=1 or ask[0].start()<h.end():return None
    a=ask[0]
    ask_text=q[a.end():].rstrip(" .?")
    ask_text=re.sub(r"^(?:the|its)\s+","",ask_text,flags=re.I)
    data=q[h.end():a.start()].rstrip(" .;,")
    wanted=tuple(required)+tuple(optional)
    names="|".join(re.escape(n) for n in sorted(wanted,key=len,reverse=True))
    # Section payloads may contain commas, semicolons, vectors and matrices.
    # The next section name is the only delimiter.
    split=re.split(r"\s*(?:;|,|\.\s+|\band\b)\s*(?="+names+r"\s*(?:=|:|\bis\b))",data,flags=re.I)
    found={}
    for row in split:
        p=re.fullmatch(r"("+names+r")\s*(?:=|:|\bis\b)\s*(.+)",row.strip(),re.I)
        if not p:return None
        k=p[1].casefold()
        if k in found:return None
        found[k]=p[2].strip()
    if not set(required)<=found.keys():return None
    return found,ask_text


def fractions(raw, *, maxn=32):
    if raw.startswith("[") and raw.endswith("]"):raw=raw[1:-1]
    fields=re.split(r"\s*,\s*",raw.strip())
    if not 1<=len(fields)<=maxn:return None
    result=[]
    for v in fields:
        if not re.fullmatch(_NUMBER+r"(?:/\d+)?",v):return None
        try:
            if "/" in v:
                n,d=v.split("/")
                val=Fraction(n)/int(d)
            else: val=Fraction(v)
            if len(v)>40 or abs(val)>10**100:return None
        except (ValueError,ZeroDivisionError):
            return None
        result.append(val)
    return tuple(result)


def matrix(raw, *, maxn=16, maxm=32):
    """Matrix written [r11,r12; r21,r22] or [[r11,r12],[r21,r22]]."""
    s=raw.strip()
    if s.startswith("[[") and s.endswith("]]"):
        rows=re.split(r"\]\s*,\s*\[",s[2:-2])
    elif s.startswith("[") and s.endswith("]"):
        rows=s[1:-1].split(";")
    else:return None
    if not 1<=len(rows)<=maxn:return None
    parsed=tuple(fractions(x.strip(),maxn=maxm) for x in rows)
    if not all(parsed) or len({len(r) for r in parsed})!=1:return None
    return parsed


def exact_solve(a,b):
    """Rational Gaussian elimination, including overdetermined systems.

    Return only a unique exact solution satisfying every original row.
    """
    if not a or len(a)!=len(b) or not a[0]:return None
    n=len(a[0])
    if any(len(r)!=n for r in a) or n>32 or len(a)>64:return None
    original=tuple(tuple(Fraction(x) for x in r) for r in a)
    target=tuple(Fraction(x) for x in b)
    m=[list(r)+( [v] ) for r,v in zip(original,target)]
    j=0;piv=[]
    for i in range(n):
        k=next((k for k in range(j,len(m)) if m[k][i]),None)
        if k is None:continue
        m[k],m[j]=m[j],m[k]
        fac=m[j][i]
        m[j]=[v/fac for v in m[j]]
        for k in range(len(m)):
            if k==j:continue
            fac=m[k][i]
            if fac:m[k]=[v-fac*w for v,w in zip(m[k],m[j])]
        piv.append(i);j+=1
    if len(piv)!=n or any(not any(r[:-1]) and r[-1] for r in m):return None
    x=tuple(m[i][-1] for i in range(n))
    if any(sum(t*y for t,y in zip(r,x))!=v for r,v in zip(original,target)):return None
    return x


def request_unit(ask):
    label,sep,name=ask.rpartition(" in ")
    if not sep:return ask,None
    d=unit(name)
    return (label,d) if d is not None else (ask,None)


def result(law,x,dim,si,trace,display=None):
    if display is not None and display.dimensions!=dim:return None
    value=float(x)
    return Value(law,value,dim,si,tuple(trace),display) if math.isfinite(value) else None


def reader(question,choices,observers):
    try:
        values=tuple(v for f in observers if (v:=f(question)) is not None)
        return match(values[0],choices) if len(values)==1 else ()
    except (ArithmeticError,ValueError,OverflowError,IndexError,TypeError,re.error):
        return ()
