# SPDX-License-Identifier: Apache-2.0
"""Bounded text quantities and literal choice binding for independent models."""
from __future__ import annotations

from fractions import Fraction as F
from math import isfinite
import mmlu_regex_cache as re

N = r"[+-]?(?:\d{1,3}(?:,\d{3})+|\d+)(?:\.\d+)?(?:/[1-9]\d*)?|[+-]?\.\d+"
NUM = rf"(?:{N})"
PCT = rf"({NUM})\s*(%)?"
ASK = r"(?:calculate|compute|determine|find|give|what (?:is|are|will be)|how (?:much|many))\s+(?:the\s+)?"
SEQ = r"\[[^\[\]]{1,5000}\]"


def clean(text):
    return " ".join(text.lower().replace("−", "-").replace("–", "-").replace("’", "'")
                    .replace("percent", "%").strip().rstrip("?.").split())


def number(s):
    try:
        val = F(str(s).replace(",", ""))
        if abs(val) <= 10**18 and val.denominator <= 10**18:
            return val
    except (ValueError, ZeroDivisionError, OverflowError):
        pass
    raise ValueError("invalid bounded quantity")


def ratio(s, unit):
    return number(s)/(100 if unit == "%" else 1)


def seq(s):
    if not re.fullmatch(SEQ, s):
        raise ValueError("invalid vector")
    a = tuple(number(x.strip()) for x in s[1:-1].split(","))
    if not 1 <= len(a) <= 200:
        raise ValueError("invalid vector length")
    return a


def field(q, names, *, rate=False, cash=False):
    """Find one explicitly named scalar regardless of prose field order."""
    prefix = r"\$\s*|usd\s*" if cash else ""
    prefix = r"(?:" + prefix + r")?" if prefix else ""
    suffix = r"\s*(%)?" if rate else ""
    regex = rf"(?<![\w-])(?:{names})\s*(?:=|:|is|of|at|was|are|equals?|costs?|\s)\s*{prefix}({NUM}){suffix}(?![\w/%]|\.[0-9]|,\d)"
    matches = re.findall(regex, q)
    vals = {ratio(v, u) for v, u in matches} if rate else {number(v) for v in matches}
    if len(vals) == 1:
        return vals.pop()
    raise ValueError("missing or ambiguous field")


def field_vector(q, names):
    entries=re.findall(rf"\b(?:{names})\s*(?:is|are|=|:|of)\s*({SEQ})", q)
    vals={seq(v) for v in entries}
    if len(vals)==1:
        return vals.pop()
    raise ValueError("vector not unique")


def match_numeric(value, choices, kind="number", *, approximate=False, units=()):
    """Select only unique equal/reasonably rounded values; nearest only if asked."""
    found=[]; rounded=[]; scores=[]; valid=0
    for i,c in enumerate(choices):
        s=clean(c)
        m=re.fullmatch(rf"(?P<prefix>\$|usd\s*)?\s*(?P<n>{NUM})\s*(?P<suffix>%|[a-z][a-z /-]*)?",s)
        if not m:
            continue
        p,n,u=m["prefix"],m["n"],m["suffix"]
        if kind=="rate":
            if p or u not in (None,"%"): continue
            scale=F(100 if u=="%" else 1)
            v=number(n)/scale
        else:
            if p and kind!="cash":continue
            if u not in (None,*units, *(("dollars","usd") if kind=="cash" else ())):continue
            v=number(n); scale=F(1)
        valid+=1
        distance=abs(float(v)-float(value))
        scores.append((distance,i))
        if v==value or isinstance(value,float) and distance<=1e-12*max(1,abs(value)):
            found.append(i)
        # Rounded outputs require conventional decimal places, not arbitrary precision.
        if approximate and "/" not in n:
            decimal_places=len(n.split(".",1)[1]) if "." in n else 0
            delta=float(F(1,10**decimal_places)/scale)/2
            if distance<=delta+1e-12:
                rounded.append(i)
    if found:
        return found[0] if len(found)==1 else None
    if len(rounded)==1:
        return rounded[0]
    return None


def result(rule, trace, value, choices, kind="number", *, approximate=False, units=()):
    try:
        if not isfinite(float(value)) or abs(value)>10**20:
            return None
        j=match_numeric(value, choices, kind, approximate=approximate, units=units)
        return None if j is None else (j, rule, trace, str(value))
    except (ValueError, TypeError, ZeroDivisionError, OverflowError):
        return None


def vector_result(rule, trace, value, choices):
    value=tuple(value)
    matches=[]
    for i,c in enumerate(choices):
        s=clean(c)
        if s.startswith("(") and s.endswith(")"):
            s="["+s[1:-1]+"]"
        try:
            if seq(s)==value: matches.append(i)
        except ValueError:
            continue
    return (matches[0],rule,trace,str(value)) if len(matches)==1 else None


_TIME_UNITS={
    "ms":F(1,1000),"millisecond":F(1,1000),"milliseconds":F(1,1000),
    "s":F(1),"second":F(1),"seconds":F(1),"sec":F(1),
    "min":F(60),"minute":F(60),"minutes":F(60),
    "hr":F(3600),"hour":F(3600),"hours":F(3600),
    "day":F(86400),"days":F(86400),"week":F(604800),"weeks":F(604800),
}
_TIME_LABEL=r"milliseconds?|seconds?|minutes?|hours?|days?|weeks?|ms|min|sec|hr"
def time_result(rule,trace,value,choices,question,*,power=1,approximate=False):
    """Retain source-unit identity; never equate unequal clock units."""
    base={_TIME_UNITS[x] for x in re.findall(rf"\b(?:{_TIME_LABEL})\b",question)}
    if re.search(r"\b(?:in|\d+)\s+s\b",question):base.add(F(1))
    if len(base)>1:return None
    src=next(iter(base),None)
    exact=[]; looser=[]
    for i,choice in enumerate(choices):
        m=re.fullmatch(rf"({NUM})\s*({_TIME_LABEL}|s|time units)?\s*(\^2|squared)?",clean(choice))
        if not m:continue
        n,u,squared=m.groups()
        if squared and (power!=2 or u in (None,"time units")):continue
        if u in (None,"time units"):
            if u=="time units" and src is not None:continue
            scale=F(1)
        else:
            if src is None or (power==2 and not squared):continue
            scale=(src/_TIME_UNITS[u])**power
        val=value*scale
        try:
            parsed=number(n)
        except ValueError:
            continue
        if parsed==val or isinstance(val,float) and abs(parsed-val)<=1e-12*max(1,abs(val)):
            exact.append(i)
        elif approximate and "/" not in n:
            places=len(n.split(".",1)[1]) if "." in n else 0
            if abs(parsed-val)<=F(1,2*10**places)+1e-12:
                looser.append(i)
    hits=exact or looser
    return (hits[0],rule,trace,str(value)) if len(hits)==1 else None
