# SPDX-License-Identifier: Apache-2.0
"""R46 independent finite reasoning readers, agreement and reversal checked."""
from mmlu_r46_constraint_ops import infer as constraints
from mmlu_r46_probability_ops import infer as probability
from mmlu_r46_markov_ops import infer as markov
from mmlu_r46_combinatorial_opt import infer as combinatorial
from mmlu_r46_linear_opt import infer as linear_opt
from mmlu_r46_decision_tree import infer as decision_tree
from mmlu_r46_bayesian_network import infer as bayesian_network
import re
_READERS=(constraints,probability,markov,combinatorial,linear_opt,decision_tree,bayesian_network)

def infer(question,choices,*,numeric_only=False):
    if not isinstance(question,str) or not isinstance(choices,(tuple,list)) or not 2<=len(choices)<=26:return None
    if any(not isinstance(c,str) or not c.strip() for c in choices):return None
    reversed_choices=tuple(reversed(choices));hits=[]
    for f in _READERS:
        try:
            a=f(question,choices,numeric_only=numeric_only);b=f(question,reversed_choices,numeric_only=numeric_only)
        except (ValueError,ArithmeticError,TypeError,IndexError,KeyError,RecursionError,re.error):return None
        if a is None:
            if b is not None:return None
            continue
        if len(a)!=4 or type(a[0]) is not int or not 0<=a[0]<len(choices) or b!=(len(choices)-1-a[0],*a[1:]):return None
        hits.append(a)
    if not hits or len({a[0] for a in hits})!=1:return None
    return hits[0]
