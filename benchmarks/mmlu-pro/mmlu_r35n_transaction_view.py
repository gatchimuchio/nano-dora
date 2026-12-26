# SPDX-License-Identifier: Apache-2.0
"""View equivalence of two complete non-aborting transaction schedules."""
import re
from collections import defaultdict
from mmlu_r34n_constraints import guarded
from mmlu_transaction_schedules import schedule,_OP
from mmlu_r35n_logic_support import bind_bool
from mmlu_model_support import clean
def semantics(raw):
    schedule(raw)
    tx=defaultdict(list);last={};reads={};commits=set()
    for token in re.split(r"\s*[,;]\s*|\s+",raw.strip()):
        m=_OP.fullmatch(token);op,i,x=m[1] or m[4],int(m[2] or m[5]),m[3]
        tx[i].append((op,x));key=(i,len(tx[i]))
        if op=="c":commits.add(i)
        elif op=="r":reads[key]=last.get(x)
        elif op=="w":last[x]=key
    if commits!=set(tx):raise ValueError("need complete schedules")
    return dict(tx),{k:v[0] if v else None for k,v in reads.items()},{x:v[0] for x,v in last.items()}
@guarded
def infer(q,choices):
    m=re.fullmatch(r"compare schedules: a: (.+?)\. b: (.+?)\. are these schedules view-equivalent",clean(q))
    if not m:return None
    a,b=semantics(m[1]),semantics(m[2])
    if a[0]!=b[0]:return None
    return bind_bool(choices,a[1:]==b[1:],"r35_transaction_view","compare each read's source transaction and final writer, including reads from initial state")
