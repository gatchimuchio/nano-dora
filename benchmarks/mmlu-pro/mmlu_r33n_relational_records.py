# SPDX-License-Identifier: Apache-2.0
"""Finite explicit typed relation records; no external database."""
from fractions import Fraction as F
import re
from mmlu_model_support import NUM,number,clean
N=r"[a-z][a-z0-9_]{0,20}"
VALUE=rf"(?:{NUM}|{N})"
def scalar(s):
    s=s.strip()
    if re.fullmatch(NUM,s):return number(s)
    if re.fullmatch(N,s):return s
    raise ValueError("unsupported record value")
def rows(text,width):
    text=text.strip()
    if text=="{}":return ()
    if not re.fullmatch(r"\{\s*\([^()]*\)(?:\s*,\s*\([^()]*\))*\s*\}",text):return None
    data=[]
    for s in re.findall(r"\(([^()]*)\)",text):
        vals=tuple(scalar(v) for v in s.split(","))
        if len(vals)!=width:return None
        data.append(vals)
    if len(data)>120 or len(set(data))!=len(data):return None
    for col in zip(*data):
        if len({type(v) for v in col})!=1:return None
    return tuple(data)
def parse(raw):
    tables={}
    for s in re.split(r"\s*;\s*",raw.strip()):
        m=re.fullmatch(rf"({N})\(\s*({N}(?:\s*,\s*{N})*)\s*\)\s*=\s*(\{{.*\}})",s)
        if not m or m[1] in tables:return None
        cols=tuple(x.strip() for x in m[2].split(","))
        if len(cols)>12 or len(cols)!=len(set(cols)):return None
        rs=rows(m[3],len(cols))
        if rs is None:return None
        tables[m[1]]=(cols,rs)
    return tables if 1<=len(tables)<=8 else None
def split(q):
    q=clean(q)
    m=re.fullmatch(r"(?:relations|tables|relation|table)\s*:\s*(.+)[.;]\s*(?:query\s*:\s*)?(.+)",q)
    if not m:return None
    data=parse(m[1])
    return (data,m[2]) if data else None
def predicate(raw,cols):
    m=re.fullmatch(rf"({N})\s*(<=|>=|!=|=|<|>)\s*({VALUE})",raw)
    if not m or m[1] not in cols:return None
    idx=cols.index(m[1]);op=m[2];v=scalar(m[3])
    def test(row):
        x=row[idx]
        if type(x)!=type(v):raise ValueError("type mismatch")
        if op not in ("=","!=") and type(x)!=F:raise ValueError("ordered comparison needs number")
        if op=="=":return x==v
        if op=="!=":return x!=v
        return {"<":x<v,">":x>v,"<=":x<=v,">=":x>=v}[op]
    return test
def select(rs,cols,where):
    if not where:return rs
    ps=[predicate(p,cols) for p in re.split(r"\s+and\s+",where)]
    if None in ps or len(ps)>8:raise ValueError("invalid predicate")
    return tuple(r for r in rs if all(p(r) for p in ps))
def project(rs,cols,targets):
    if not targets or len(set(targets))!=len(targets) or not set(targets)<=set(cols):raise ValueError("projection field")
    ix=tuple(cols.index(x) for x in targets)
    return frozenset(tuple(r[i] for i in ix) for r in rs)
def bind(choices,rs,width,law,trace):
    hits=[]
    for i,c in enumerate(choices):
        try:v=rows(clean(c),width)
        except ValueError:continue
        if v is not None and frozenset(v)==rs:hits.append(i)
    if len(hits)==1:return hits[0],law,trace,repr(sorted(rs,key=repr))
    return None

def bounded(reader):
    from functools import wraps
    @wraps(reader)
    def guarded(q,choices):
        if not isinstance(q,str) or len(q)>6000 or not 2<=len(choices)<=26:return None
        try:return reader(q,choices)
        except (ValueError,TypeError,ArithmeticError,KeyError,IndexError,re.error):return None
    return guarded
