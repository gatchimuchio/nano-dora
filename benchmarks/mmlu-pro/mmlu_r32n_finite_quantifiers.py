# SPDX-License-Identifier: Apache-2.0
"""Finite explicitly closed unary/binary interpretations and quantified formulas."""
import re
from mmlu_model_support import clean
from mmlu_r31n_logic_ast import parse,truth,variables
from mmlu_r32n_set_language import literal
from mmlu_r32n_finite_relation import relation
Q=re.compile(r"^(forall|exists|for all|there exists|∀|∃)\s*([a-z])(?=\s|[,.:])\s*[,.:]?\s*")
ATOM=re.compile(r"\b([a-z][a-z0-9_]{0,15})\(\s*([a-z])(?:\s*,\s*([a-z]))?\s*\)")
def evaluation(s,u,ps):
    s=s.strip();qs=[]
    while (m:=Q.match(s)):
        if m[2] in [x for _,x in qs] or len(qs)>=4:return None
        qs.append((m[1] in ("forall","for all","∀"),m[2]));s=s[m.end():]
    if not qs or len(u)**len(qs)>10000:return None
    names={x for _,x in qs};atoms=[]
    def sub(m):
        args=tuple(x for x in (m[2],m[3]) if x is not None)
        if m[1] not in ps or not set(args)<=names or ps[m[1]][0]!=len(args):raise ValueError
        atom=(m[1],args)
        if atom not in atoms:atoms.append(atom)
        return "term"+str(atoms.index(atom))
    try:formula=parse(ATOM.sub(sub,s))
    except ValueError:return None
    if formula is None or not atoms or not variables(formula)<={f"term{i}" for i in range(len(atoms))}:return None
    def run(j,w):
        if j==len(qs):
            a={}
            for i,(p,args) in enumerate(atoms):
                arity,ext=ps[p];vals=tuple(w[x] for x in args)
                a[f"term{i}"]=(vals[0] if arity==1 else vals) in ext
            return truth(formula,a)
        universal,v=qs[j];vs=(run(j+1,{**w,v:x}) for x in u)
        return all(vs) if universal else any(vs)
    return run(0,{})
def infer(q,choices):
    q=clean(q)
    m=re.fullmatch(r"(?:given (?:the )?finite universe|finite universe|universe)\s*(?:u\s*=\s*)?(\{[^{}]*\})[;,]\s*(.+)[.;]\s*which(?: of the following)?(?: (?:formula|statement|proposition))? is (true|false|correct|incorrect)",q)
    if not m:return None
    u=literal(m[1]);ps={}
    if not u or len(u)>30:return None
    for row in re.split(r"\s*;\s*",m[2]):
        p=re.fullmatch(r"(?:predicate|relation) ([a-z][a-z0-9_]{0,15})\s*=\s*(\{.*\})",row)
        if not p or p[1] in ps:return None
        if row.startswith("predicate"):
            v=literal(p[2])
            if v is None or not v<=u:return None
            ps[p[1]]=(1,v)
        else:
            v=relation(p[2])
            if v is None or any(x not in u for pair in v for x in pair):return None
            ps[p[1]]=(2,v)
    if not 1<=len(ps)<=8:return None
    rs=[evaluation(clean(c),tuple(sorted(u)),ps) for c in choices]
    if None in rs:return None
    want=m[3] in ("true","correct");hits=[i for i,v in enumerate(rs) if v==want]
    if len(hits)==1:return hits[0],"r32_finite_quantified_truth",f"finite interpretation {sorted(ps)}; outcomes={rs}",str(want).lower()
    return None
