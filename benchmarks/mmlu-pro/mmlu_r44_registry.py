# SPDX-License-Identifier: Apache-2.0
"""R44 independent readers, entered only after existing non-application."""
import re
from mmlu_r44_quantitative import infer as quantitative
from mmlu_r44_finite_logic import infer as finite_logic
from mmlu_r44_series_records import infer as series_records
from mmlu_r44k_relationships import infer as knowledge

def scientific(question,choices,*,numeric_only=False):
    from nanodora.scientific_natural_r34 import find_scientific_natural_r34 as solve
    hits=solve(question,choices)
    if not hits:
        return None
    if len(hits)!=1:
        raise ValueError("competing scientific interpretations")
    i,law,value,unit,trace=hits[0]
    if numeric_only and (isinstance(value,str) or unit=="relation"):
        return None
    return i,"r44_"+law,"; ".join(trace),str(value)

_READERS=(quantitative,finite_logic,series_records,knowledge,scientific)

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
        from mmlu_r45_registry import infer as expanded
        return expanded(question,choices,numeric_only=numeric_only)
    if len({p[0] for p in hits})!=1:
        return None
    return hits[0]
