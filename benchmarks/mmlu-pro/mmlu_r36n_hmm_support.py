# SPDX-License-Identifier: Apache-2.0
"""Exact finite hidden Markov model, conditioning at explicit observation steps."""
import re
from fractions import Fraction as F
from mmlu_r35n_logic_support import NAME
from mmlu_r36n_criteria_support import NUM
from mmlu_model_support import clean
def roster(raw):
    xs=tuple(x.strip() for x in raw.split(","))
    if not 1<=len(xs)<=10 or len(set(xs))!=len(xs) or not all(re.fullmatch(NAME,x) for x in xs):raise ValueError("named order")
    return xs
def vector(s,n):
    vs=tuple(x.strip() for x in s.split(","))
    if len(vs)!=n or not all(re.fullmatch(NUM,v) for v in vs):raise ValueError("probability vector")
    p=tuple(map(F,vs))
    if any(x<0 or x>1 for x in p) or sum(p)!=1:raise ValueError("normalization")
    return p
def matrix(raw,n,m):
    rows=tuple(x.strip() for x in raw.split(";"))
    if len(rows)!=n or not all(re.fullmatch(r"\([^()]+\)",x) for x in rows):raise ValueError("matrix")
    return tuple(vector(r[1:-1],m) for r in rows)
def read(q):
    m=re.fullmatch(r"hidden markov model: states=\(([^()]+)\); symbols=\(([^()]+)\); prior=\(([^()]+)\); transition rows=\[(.+?)\]; emission rows=\[(.+?)\]; observations=\(([^()]+)\)\. (.+)",clean(q))
    if not m:return None
    ns,sy=roster(m[1]),roster(m[2]);n=len(ns);p=vector(m[3],n);a=matrix(m[4],n,n);b=matrix(m[5],n,len(sy))
    xs=tuple(x.strip() for x in m[6].split(","))
    if not 1<=len(xs)<=24 or not set(xs)<=set(sy):raise ValueError("observation")
    return ns,sy,p,a,b,tuple(sy.index(x) for x in xs),m[7]
def forward(p,a,b,xs):
    n=len(p);f=[tuple(p[i]*b[i][xs[0]] for i in range(n))]
    for x in xs[1:]:f.append(tuple(sum(f[-1][i]*a[i][j] for i in range(n))*b[j][x] for j in range(n)))
    return tuple(f)
def backward(a,b,xs):
    n=len(a);v=[tuple(F(1) for _ in a)]
    for x in reversed(xs[1:]):v.append(tuple(sum(a[i][j]*b[j][x]*v[-1][j] for j in range(n)) for i in range(n)))
    return tuple(reversed(v))
