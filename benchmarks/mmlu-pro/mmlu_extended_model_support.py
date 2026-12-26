# SPDX-License-Identifier: Apache-2.0
"""Strict complete-record helpers for independent finite models."""
import re
from fractions import Fraction as F
from mmlu_model_support import clean,number,NUM,seq,SEQ,result,vector_result

ASK=r"(?:find|calculate|compute|determine|what is|how many)\s+(?:the\s+)?"
V=SEQ
M=r"\[\s*\[[^\[\]]+\](?:\s*,\s*\[[^\[\]]+\])*\s*\]"
ID=r"[a-z][a-z0-9_]{0,15}"
IDS=rf"\[\s*(?:{ID}(?:\s*,\s*{ID})*)?\s*\]"

def matrix(raw):
    if not re.fullmatch(M,raw):raise ValueError("invalid matrix")
    rows=tuple(seq(x) for x in re.findall(V,raw))
    if not 1<=len(rows)<=20 or len({len(r) for r in rows})!=1 or len(rows[0])>30:
        raise ValueError("matrix shape")
    return rows

def ids(raw):
    if not re.fullmatch(IDS,raw):raise ValueError("invalid identifiers")
    return tuple(x.strip() for x in raw[1:-1].split(",")) if raw[1:-1].strip() else ()

def bounded_int(x,lo=0,hi=10**9):
    x=number(x)
    if x.denominator!=1 or not lo<=x<=hi:raise ValueError("invalid integer")
    return int(x)

def unique(rule,trace,value,choices,parse):
    hits=[]
    for i,c in enumerate(choices):
        try:
            if parse(clean(c))==value:hits.append(i)
        except (ValueError,TypeError,ZeroDivisionError,OverflowError):
            continue
    return (hits[0],rule,trace,str(value)) if len(hits)==1 else None

def yes_no(rule,trace,value,choices):
    return unique(rule,trace,value,choices,lambda x:{"yes":True,"true":True,"no":False,"false":False}[x] if x in ("yes","true","no","false") else None)

def matrix_result(rule,trace,value,choices):
    return unique(rule,trace,tuple(tuple(row) for row in value),choices,matrix)
