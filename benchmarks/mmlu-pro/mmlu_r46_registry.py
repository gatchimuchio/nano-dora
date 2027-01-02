# SPDX-License-Identifier: Apache-2.0
"""R46 independent composable reasoning readers, strict consensus on proofs."""
import re
from mmlu_r46_quantitative_inverse import infer as inverse
from mmlu_r46_quantitative_network import infer as network
from mmlu_r46_polynomial_ops import infer as polynomial
from mmlu_r46_relation_horn import infer as horn
from mmlu_r46_constraint_ops import infer as constraints
from mmlu_r46_probability_ops import infer as probability
from mmlu_r46_markov_ops import infer as markov
from mmlu_r46_combinatorial_opt import infer as combinatorial
from mmlu_r46_linear_opt import infer as linear_opt
from mmlu_r46_decision_tree import infer as decision_tree
from mmlu_r46_bayesian_network import infer as bayesian_network
from mmlu_r46k_relationships import infer as knowledge

def scientific(question,choices,*,numeric_only=False):
    from nanodora.scientific_natural_r36 import find_scientific_natural_r36 as solve
    hits=solve(question,choices)
    if not hits:return None
    if len(hits)!=1:raise ValueError("competing scientific interpretations")
    i,law,value,unit,trace=hits[0]
    if numeric_only and (isinstance(value,str) or unit=="relation"):return None
    return i,"r46_"+law,"; ".join(trace),str(value)

_READERS=(inverse,network,polynomial,horn,constraints,probability,markov,combinatorial,
          linear_opt,decision_tree,bayesian_network,knowledge,scientific)

def infer(question,choices,*,numeric_only=False):
    if not isinstance(question,str) or not isinstance(choices,(list,tuple)) or not 2<=len(choices)<=26:
        return None
    if any(not isinstance(c,str) or not c.strip() for c in choices):return None
    choices=tuple(choices);reverse=choices[::-1];hits=[]
    for reader in _READERS:
        try:
            a=reader(question,choices,numeric_only=numeric_only)
            b=reader(question,reverse,numeric_only=numeric_only)
        except (ArithmeticError,ValueError,TypeError,IndexError,KeyError,RecursionError,re.error):
            return None
        if a is None:
            if b is not None:return None
            continue
        if len(a)!=4 or type(a[0]) is not int or not 0<=a[0]<len(choices):return None
        if b!=(len(choices)-1-a[0],*a[1:]):return None
        hits.append(a)
    if not hits or len({p[0] for p in hits})!=1:return None
    return hits[0]
