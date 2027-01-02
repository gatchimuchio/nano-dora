# SPDX-License-Identifier: Apache-2.0
"""Independent R41 readers; an earlier proof is never replaced."""
from mmlu_r41_quantitative import infer as quantities
from mmlu_r41_narrative import infer as narrative
from mmlu_r41k_relationships import infer as knowledge
import re

_ERROR=object()

def _call(solve, question, choices, flags):
    try:
        return solve(question, choices, **flags)
    except (ArithmeticError,ValueError,TypeError,IndexError,KeyError,re.error):
        return _ERROR


def infer(question,choices,*,numeric_only=False):
    # Numeric-only mode is a contract of the existing expanded registry.
    readers = ((quantities, {"numeric_only": True}), (narrative, {"numeric_only": True})) if numeric_only else (
        (quantities, {}), (narrative, {}), (knowledge, {}))
    results=[_call(solve,question,choices,flags) for solve,flags in readers]
    if any(a is _ERROR for a in results):
        return None
    hits=[a for a in results if a is not None]
    if not hits:
        reverse=tuple(reversed(choices))
        if any(_call(solve,question,reverse,flags) is not None for solve,flags in readers):
            return None
        from nanodora.scientific_natural_r32 import find_scientific_natural_r32
        from nanodora.finite_table_relations import inline_proof
        scientific=find_scientific_natural_r32(question,choices)
        if scientific:
            if len(scientific)!=1:
                return None
            i,law,value,unit,trace=scientific[0]
            expected=(len(choices)-1-i,law,value,unit,trace)
            if find_scientific_natural_r32(question,reverse)!=(expected,):
                return None
            return i,"r42_"+law,"; ".join(trace),str(value)
        # R43 only supplements complete non-application of R42.
        if find_scientific_natural_r32(question,reverse):
            return None
        from nanodora.scientific_natural_r33 import find_scientific_natural_r33
        newer=find_scientific_natural_r33(question,choices)
        if newer:
            if len(newer)!=1:
                return None
            i,law,value,unit,trace=newer[0]
            if find_scientific_natural_r33(question,reverse)!=((len(choices)-1-i,law,value,unit,trace),):
                return None
            return i,"r43_"+law,"; ".join(trace),str(value)
        if find_scientific_natural_r33(question,reverse):
            return None
        if not numeric_only:
            relational=inline_proof(question,choices)
            if relational:
                i,trace=relational
                if inline_proof(question,reverse)==(len(choices)-1-i,trace):
                    return i,"r42_finite_relational","; ".join(trace),choices[i]
            if relational or inline_proof(question,reverse):
                return None
        # The record reader supports scalar numeric and categorical results.
        # Numeric-only mode may accept only exact numeric candidate text.
        from nanodora.observed_record_relations import inline_proof as observed
        p=observed(question,choices)
        if p is not None and observed(question,reverse)==(len(choices)-1-p[0],p[1]):
            i,trace=p
            if not numeric_only or re.fullmatch(r"[+-]?\d+(?:\.\d+)?",choices[i].strip()):
                return i,"r43_observed_record","; ".join(trace),choices[i]
        # Preserve every observed older result, including an asymmetric
        # candidate proof or a categorical proof refused in numeric mode.
        if p is not None or observed(question,reverse) is not None:
            return None
        from mmlu_r44_registry import infer as expanded
        return expanded(question,choices,numeric_only=numeric_only)
    reversed_choices=tuple(reversed(choices))
    for a,(solve,flags) in zip(results,readers):
        b=_call(solve,question,reversed_choices,flags)
        if b is _ERROR:
            return None
        if a is None:
            if b is not None:
                return None
            continue
        if len(a)!=4 or type(a[0]) is not int or not 0<=a[0]<len(choices):
            return None
        if b is None or len(b)!=4 or b[0]!=len(choices)-1-a[0] or b[1:]!=a[1:]:
            return None
    return hits[0] if len({p[0] for p in hits})==1 else None

