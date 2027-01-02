# SPDX-License-Identifier: Apache-2.0
"""R45 supplemental proof routes; accepted only on choice-order invariant consensus."""
import re
from mmlu_r45_quantitative import infer as quantitative
from mmlu_r45_graph_ops import infer as graph
from mmlu_r45_set_relation_ops import infer as sets
from mmlu_r45_matrix_ops import infer as matrices
from mmlu_r45_schedule_ops import infer as schedule
from mmlu_r45_automata_ops import infer as automata
from mmlu_r45_finite_algebra_ops import infer as algebra
from mmlu_r45_verbal_linear_ops import infer as verbal
from mmlu_r45k_relationships import infer as knowledge


def scientific(question,choices,*,numeric_only=False):
    from nanodora.scientific_natural_r35 import find_scientific_natural_r35 as solve
    hits=solve(question,choices)
    if not hits:
        return None
    if len(hits)!=1:
        raise ValueError("competing scientific interpretations")
    i,law,value,unit,trace=hits[0]
    if numeric_only and (isinstance(value,str) or unit=="relation"):
        return None
    return i,"r45_"+law,"; ".join(trace),str(value)

_READERS=(quantitative,graph,sets,matrices,schedule,automata,algebra,verbal,knowledge,scientific)

def infer(question,choices,*,numeric_only=False):
    if not isinstance(question,str) or not isinstance(choices,(list,tuple)) or not 2<=len(choices)<=26:
        return None
    if any(not isinstance(c,str) or not c.strip() for c in choices):
        return None
    choices=tuple(choices)
    reverse=choices[::-1]
    hits=[]
    for reader in _READERS:
        try:
            a=reader(question,choices,numeric_only=numeric_only)
            b=reader(question,reverse,numeric_only=numeric_only)
        except (ArithmeticError,ValueError,TypeError,IndexError,KeyError,RecursionError,re.error):
            return None
        if a is None:
            if b is not None:
                return None
            continue
        if len(a)!=4 or type(a[0]) is not int or not 0<=a[0]<len(choices):
            return None
        if b!=(len(choices)-1-a[0],*a[1:]):
            return None
        hits.append(a)
    if not hits:
        from mmlu_r46_registry import infer as expanded
        return expanded(question,choices,numeric_only=numeric_only)
    if len({p[0] for p in hits})!=1:
        return None
    return hits[0]
