# SPDX-License-Identifier: Apache-2.0
"""R39 independent capability arbitration. Established R28–38 proofs remain first."""
import re
from mmlu_r37n_numeric_guard import safe_numeric_text
from mmlu_r39q_registry import infer as quantitative
from mmlu_r39x_relation_worlds import infer as relation_worlds
from mmlu_r39x_science import infer as science
from mmlu_r39x_composed import infer as composed
from mmlu_r39x_exact_scenarios import infer as scenarios

def infer(question,choices,*,numeric_only=False):
    if not safe_numeric_text(question,choices):return None
    if numeric_only:
        readers=(quantitative,science,relation_worlds,scenarios)
    else:
        from mmlu_r39k_graphs import selected_graph_readers
        graphs=selected_graph_readers(question,choices)
        readers=(quantitative,science,relation_worlds,scenarios,*graphs,*((composed,) if graphs else ()))
    matches=[]
    for reader in readers:
        try: p=reader(question,choices)
        except (ArithmeticError,ValueError,TypeError,IndexError,KeyError,re.error):continue
        if p is not None:
            if len(p)!=4 or type(p[0]) is not int or not 0<=p[0]<len(choices):return None
            matches.append(p)
    if not matches:
        from mmlu_r40_registry import infer as infer_r40
        return infer_r40(question,choices,numeric_only=numeric_only)
    if len({p[0] for p in matches})!=1:return None
    return matches[0]
