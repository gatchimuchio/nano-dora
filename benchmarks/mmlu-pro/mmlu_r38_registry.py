# SPDX-License-Identifier: Apache-2.0
"""R38 proof-family arbitration, reached only after established proofs."""
import re
from mmlu_r37n_numeric_guard import safe_numeric_text
from mmlu_r38q_registry import infer as quantitative
from mmlu_r38x_population_bounds import infer as population_bounds
from mmlu_r38x_transition import infer as transition
from mmlu_r38x_network_reliability import infer as network
from mmlu_r38x_named_quantifiers import infer as named_quantifiers
from mmlu_r38k_graphs import selected_graph_readers
from mmlu_r38x_composed import infer as composed

_CROSS=(population_bounds,transition,network,named_quantifiers)
_NUMERIC=(population_bounds,transition,network)

def infer(question,choices,*,numeric_only=False):
    if not safe_numeric_text(question,choices):return None
    readers=(quantitative,*_NUMERIC) if numeric_only else (quantitative,*_CROSS,*selected_graph_readers(question,choices),composed)
    matches=[]
    for reader in readers:
        try:p=reader(question,choices)
        except (ArithmeticError,ValueError,TypeError,IndexError,KeyError,re.error):continue
        if p is not None:
            if len(p)!=4 or type(p[0]) is not int or not 0<=p[0]<len(choices):return None
            matches.append(p)
    if not matches:
        from mmlu_r39_registry import infer as infer_r39
        return infer_r39(question,choices,numeric_only=numeric_only)
    if len({p[0] for p in matches})!=1:return None
    return matches[0]
