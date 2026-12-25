# SPDX-License-Identifier: Apache-2.0
"""Exact finite-state models for matrices, finite Markov chains and linear maps.

A finite task must supply the complete data and requested observable. Parsing
uses only literal numeric lists with size bounds, never Python evaluation.
"""
from fractions import Fraction
import re

_N = r"[+-]?(?:\d{1,9}(?:\.\d{1,9})?|\.\d{1,9})(?:/\d{1,9})?"
_VECTOR=rf"\[\s*{_N}(?:\s*,\s*{_N})*\s*\]"
_MATRIX=rf"\[\s*{_VECTOR}(?:\s*,\s*{_VECTOR})*\s*\]"
_ASK=r"(?:calculate|compute|find|determine|what is) (?:the )?"


def vector(raw):
    if not re.fullmatch(_VECTOR,raw):
        raise ValueError("invalid vector")
    v=tuple(Fraction(n.strip()) for n in raw[1:-1].split(","))
    if not 1<=len(v)<=12:
        raise ValueError("vector size")
    return v


def matrix(raw):
    if not re.fullmatch(_MATRIX,raw):
        raise ValueError("invalid matrix")
    rows=tuple(vector(s) for s in re.findall(_VECTOR,raw))
    if not 1<=len(rows)<=12 or len({len(r) for r in rows})!=1:
        raise ValueError("invalid matrix shape")
    return rows


def matrix_product(a,b):
    if not a or not b or len(a[0])!=len(b):
        raise ValueError("matrix shape mismatch")
    return tuple(tuple(sum(x*y for x,y in zip(r,col)) for col in zip(*b)) for r in a)


def rref(a):
    rows=[list(r) for r in a]
    rank=0
    for j in range(len(rows[0])):
        p=next((i for i in range(rank,len(rows)) if rows[i][j]),None)
        if p is None:
            continue
        rows[rank],rows[p]=rows[p],rows[rank]
        v=rows[rank][j]
        rows[rank]=[x/v for x in rows[rank]]
        for i,r in enumerate(rows):
            if i!=rank and r[j]:
                k=r[j]
                rows[i]=[x-k*y for x,y in zip(r,rows[rank])]
        rank+=1
        if rank==len(rows):
            break
    return tuple(tuple(row) for row in rows),rank


def determinant(a):
    if len(a)!=len(a[0]):
        raise ValueError("not square")
    rows=[list(r) for r in a]
    d=Fraction(1)
    for j in range(len(rows)):
        p=next((i for i in range(j,len(rows)) if rows[i][j]),None)
        if p is None:
            return Fraction(0)
        if p!=j:
            rows[j],rows[p]=rows[p],rows[j]
            d=-d
        pivot=rows[j][j]
        d*=pivot
        for i in range(j+1,len(rows)):
            k=rows[i][j]/pivot
            rows[i]=[x-k*y for x,y in zip(rows[i],rows[j])]
    return d


def markov_distribution(p,T,steps):
    if type(steps) is not int or not 0<=steps<=64 or len(p)!=len(T) or len(p)!=len(T[0]):
        raise ValueError("unsupported Markov shape or horizon")
    if any(x<0 or x>1 for row in (p,*T) for x in row) or any(sum(row)!=1 for row in (p,*T)):
        raise ValueError("non-stochastic distribution")
    row=(p,)
    for _ in range(steps):
        row=matrix_product(row,T)
    return row[0]


def normal_form(v):
    if isinstance(v,tuple):
        return "["+",".join(normal_form(x) for x in v)+"]"
    return str(v)


def task(question):
    q=" ".join(question.lower().replace("−","-").split()).rstrip("?. ")
    if m:=re.fullmatch(rf"{_ASK}(?:matrix )?product (?:of )?(?:the matrices )?({_MATRIX}) (?:and|times|\*) ({_MATRIX})",q):
        a,b=matrix(m[1]),matrix(m[2])
        return "matrix_product",f"A={normal_form(a)}; B={normal_form(b)}; AB",matrix_product(a,b),"matrix"
    if m:=re.fullmatch(rf"{_ASK}(rank|determinant|trace|reduced row echelon form) of (?:the )?(?:matrix(?: a\s*=)? )?({_MATRIX})",q):
        a=matrix(m[2])
        if m[1]=="rank":
            val=Fraction(rref(a)[1]); kind="scalar"
        elif m[1]=="determinant":
            val=determinant(a); kind="scalar"
        elif m[1]=="trace":
            if len(a)!=len(a[0]): return None
            val=sum(a[i][i] for i in range(len(a))); kind="scalar"
        else:
            val=rref(a)[0]; kind="matrix"
        return "matrix_"+m[1].replace(" ","_"),f"A={normal_form(a)}; exact {m[1]}",val,kind
    if m:=re.fullmatch(rf"(?:a |the )?markov chain has initial (?:row )?distribution\s*(?:p\s*=|=|:)?\s*({_VECTOR})\s*(?:,|and)\s*(?:row[- ]stochastic )?transition matrix\s*(?:p\s*=|=|:)?\s*({_MATRIX})[.;]\s*{_ASK}(?:state |probability )?distribution after (\d{{1,2}}) (?:steps?|transitions?)",q):
        p,T,k=vector(m[1]),matrix(m[2]),int(m[3])
        return "markov_forward",f"row p={normal_form(p)}, T={normal_form(T)}, p*T^{k}",markov_distribution(p,T,k),"vector"
    if m:=re.fullmatch(rf"{_ASK}(?:dot|inner) product of (?:the vectors )?({_VECTOR}) and ({_VECTOR})",q):
        a,b=vector(m[1]),vector(m[2])
        if len(a)!=len(b): return None
        return "dot_product",f"sum of pairwise products of {normal_form(a)} and {normal_form(b)}",sum(x*y for x,y in zip(a,b)),"scalar"


def infer(question,choices):
    if len(question)>2500 or not 2<=len(choices)<=26:
        return None
    try:
        t=task(question)
        if not t:
            return None
        law,trace,v,kind=t
        if kind=="scalar":
            if any(not re.fullmatch(_N,c.strip()) for c in choices):
                return None
            values=[Fraction(c.strip()) for c in choices]
        else:
            parser={"matrix":matrix,"vector":vector}[kind]
            values=[parser(c.strip()) for c in choices]
        hits=[i for i,c in enumerate(values) if c==v]
        if len(hits)==1:
            return hits[0],"finite_"+law,trace,normal_form(v)
    except (ValueError,KeyError,ZeroDivisionError,OverflowError):
        return None
