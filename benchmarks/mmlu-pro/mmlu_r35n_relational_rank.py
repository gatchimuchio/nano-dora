# SPDX-License-Identifier: Apache-2.0
"""SQL RANK and DENSE_RANK over explicit finite rows, with direction and key."""
import re
from fractions import Fraction as F
from mmlu_r34n_constraints import guarded
from mmlu_r33n_relational_records import split,N,VALUE,scalar
from mmlu_model_support import result
@guarded
def infer(q,choices):
    r=split(q)
    if not r:return None
    ts,t=r
    m=re.fullmatch(rf"what is (rank|dense_rank) in ({N}) ordered by ({N}) (asc|desc) for ({N})=({VALUE})",t)
    if not m or m[2] not in ts:return None
    cols,rs=ts[m[2]]
    if not {m[3],m[5]}<=set(cols):return None
    i,j=cols.index(m[3]),cols.index(m[5]);key=scalar(m[6])
    hits=[r[i] for r in rs if r[j]==key]
    if len(hits)!=1 or any(type(r[i])!=F for r in rs):return None
    better=[r[i] for r in rs if (r[i]<hits[0] if m[4]=="asc" else r[i]>hits[0])]
    v=1+(len(set(better)) if m[1]=="dense_rank" else len(better))
    return result("r35_relational_rank","count strictly better rows (rank) or distinct ordered values (dense_rank), plus one",v,choices)
