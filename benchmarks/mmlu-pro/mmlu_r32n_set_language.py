# SPDX-License-Identifier: Apache-2.0
"""Exact explicit finite sets and bounded expression evaluation."""
import re
E=r"[a-z0-9][a-z0-9_-]{0,20}"
NAME=r"[a-z][a-z0-9_]{0,12}"
def literal(s):
    m=re.fullmatch(r"\{\s*(.*?)\s*\}",s.strip())
    if not m:return None
    if not m[1]:return frozenset()
    xs=[x.strip() for x in m[1].split(",")]
    if len(xs)>80 or len(set(xs))!=len(xs) or any(not re.fullmatch(E,x) for x in xs):return None
    return frozenset(xs)
def records(s):
    d={}
    for part in re.split(r"\s*;\s*|\s*,\s*(?=[a-z][a-z0-9_]*\s*=)",s):
        m=re.fullmatch(rf"({NAME})\s*=\s*(.+)",part)
        if not m or m[1] in d:return None
        v=literal(m[2])
        if v is None:return None
        d[m[1]]=v
    if not 1<=len(d)<=12:return None
    if "u" in d and any(not v<=d["u"] for v in d.values()):return None
    return d
TOKEN=re.compile(r"\s*(symmetric difference|union|intersection|difference|complement|[∪∩∖\\△∆~'()]|[a-z][a-z0-9_]{0,12})")
OP={"union":"union","∪":"union","intersection":"intersection","∩":"intersection","difference":"difference","∖":"difference","\\":"difference","symmetric difference":"xor","△":"xor","∆":"xor"}
def eval_expr(s,sets):
    s=s.strip();ts=[];i=0
    while i<len(s):
        m=TOKEN.match(s,i)
        if not m:return None
        ts.append(m[1]);i=m.end()
    if not ts or len(ts)>50:return None
    i=0
    def expr(depth=0):
        nonlocal i
        a=unit(depth);used=None
        while i<len(ts) and ts[i] in OP:
            op=OP[ts[i]];i+=1
            if used is not None and used!=op:raise ValueError
            used=op;b=unit(depth+1)
            a={"union":a|b,"intersection":a&b,"difference":a-b,"xor":a^b}[op]
        return a
    def unit(depth=0):
        nonlocal i
        if depth>16 or i>=len(ts):raise ValueError
        t=ts[i];i+=1
        if t=="(":
            a=expr(depth+1)
            if i>=len(ts) or ts[i]!=")":raise ValueError
            i+=1
        elif t in ("~","complement"):
            if "u" not in sets:raise ValueError
            a=sets["u"]-unit(depth+1)
        elif t in sets:a=sets[t]
        else:raise ValueError
        if i<len(ts) and ts[i]=="'":
            if "u" not in sets:raise ValueError
            a=sets["u"]-a;i+=1
        return a
    try:a=expr()
    except ValueError:return None
    return a if i==len(ts) else None
