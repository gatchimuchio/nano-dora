# SPDX-License-Identifier: Apache-2.0
"""Independent closed finite-operation readers, consensus checked."""
import re
from mmlu_r45_graph_ops import infer as graph
from mmlu_r45_set_relation_ops import infer as sets
from mmlu_r45_matrix_ops import infer as matrices
from mmlu_r45_schedule_ops import infer as schedule
from mmlu_r45_automata_ops import infer as automata
from mmlu_r45_finite_algebra_ops import infer as algebra
from mmlu_r45_verbal_linear_ops import infer as verbal

_READERS=(graph,sets,matrices,schedule,automata,algebra,verbal)

def infer(question,choices,*,numeric_only=False):
    if not isinstance(question,str) or not isinstance(choices,(tuple,list)) or not 2<=len(choices)<=26:return None
    if any(not isinstance(c,str) or not c.strip() for c in choices):return None
    reverse=tuple(reversed(choices));hits=[]
    for reader in _READERS:
        try:
            a=reader(question,choices,numeric_only=numeric_only)
            b=reader(question,reverse,numeric_only=numeric_only)
        except (ArithmeticError,ValueError,TypeError,IndexError,KeyError,RecursionError,re.error):return None
        if a is None:
            if b is not None:return None
            continue
        if len(a)!=4 or type(a[0]) is not int or not 0<=a[0]<len(choices):return None
        if b!=(len(choices)-1-a[0],*a[1:]):return None
        hits.append(a)
    return hits[0] if hits and len({a[0] for a in hits})==1 else None
