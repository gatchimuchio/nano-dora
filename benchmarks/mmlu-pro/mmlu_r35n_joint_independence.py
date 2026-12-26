# SPDX-License-Identifier: Apache-2.0
"""Test pairwise conditional independence in every nonzero stratum."""
import re
from collections import defaultdict
from mmlu_r34n_constraints import guarded
from mmlu_r35n_joint_distribution import read,grouping,mass
from mmlu_r35n_logic_support import NAME,bind_bool
@guarded
def infer(q,choices):
    r=read(q)
    if not r:return None
    ns,rows,t=r
    m=re.fullmatch(rf"are ({NAME}) and ({NAME}) (?:conditionally )?independent(?: given ({NAME}(?:,\s*{NAME})*))?",t)
    if not m:return None
    a,b=m[1],m[2];keys=tuple(x.strip() for x in m[3].split(",")) if m[3] else ()
    if len({a,b,*keys})!=len(keys)+2 or not {a,b,*keys}<=set(ns):return None
    if "conditionally" in t and not keys:return None
    def check(rs):
        den=sum(w for _,w in rs);xs=defaultdict(int);ys=defaultdict(int);xy=defaultdict(int)
        for e,w in rs:xs[e[a]]+=w;ys[e[b]]+=w;xy[e[a],e[b]]+=w
        return all(xy[x,y]*den==px*py for x,px in xs.items() for y,py in ys.items())
    v=all(check(rs) for rs in grouping(rows,keys).values())
    return bind_bool(choices,v,"r35_joint_independence","joint mass times stratum mass equals product of marginals for every value pair and stratum")
