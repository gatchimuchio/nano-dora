# SPDX-License-Identifier: Apache-2.0
"""Subject-preserving alternative prose layouts with the established model compiler."""
from fractions import Fraction as F
import re
from mmlu_model_support import clean
from mmlu_r31n_projection import project,read_field,infer_models
from mmlu_r36n_model_compiler import ALL
from mmlu_r36n_numeric_guard import safe_numeric_text
def raw(q):
    if not safe_numeric_text(q):raise ValueError("numeric text bound")
    return " ".join(q.replace("−","-").replace("–","-").replace("’","'").replace("percent","%").strip().rstrip("?.").split())
def one(s):
    if not safe_numeric_text(s):raise ValueError("numeric text bound")
    ms=[x for model in ALL if (x:=project(s,model)) is not None]
    if len(ms)!=1:raise ValueError("model identity")
    return ms[0]
def route(s,choices,rule):
    p=infer_models(s,choices,ALL)
    if p:return p[0],rule+"_"+p[1],p[2],p[3]
    return None
def scalar(r,fs=None):
    o=r.output
    if o.kind not in ("number","rate","cash") or o.approximate:raise ValueError("exact scalar output only")
    v=o.solve(**(dict(r.fields) if fs is None else fs))
    if type(v) not in (int,F):raise ValueError("exact scalar")
    return F(v)
def one_field(r,s):
    hits=[]
    for k,f in r.model.fields.items():
        hit=read_field(f,s)
        if hit and hit[1]==len(s):hits.append((k,hit[0]))
    if len(hits)!=1:raise ValueError("field identity")
    return hits[0]
