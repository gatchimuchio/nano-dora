# SPDX-License-Identifier: Apache-2.0
"""Pawlak rough-set approximations under an explicit equivalence partition."""
import re
from fractions import Fraction as F
from mmlu_model_support import clean,result
from mmlu_r35n_logic_support import names,bind_bool
from mmlu_r37n_argument_support import set_answer
from mmlu_r34n_constraints import guarded
def read(q):
    m=re.fullmatch(r"rough set system: universe=(\{[^{}]+\}); equivalence classes: (.+?); target=(\{[^{}]*\})\. (.+)",clean(q))
    if not m:return None
    u=names(m[1]);p=tuple(names(x.strip()) for x in m[2].split(";"));x=names(m[3])
    if not 1<=len(u)<=100 or not p or any(not c for c in p) or frozenset.union(*p)!=u or sum(map(len,p))!=len(u) or not x<=u:raise ValueError("partition")
    lo=frozenset.union(frozenset(),*(c for c in p if c<=x));hi=frozenset.union(frozenset(),*(c for c in p if c&x))
    return u,x,p,lo,hi,m[4]
