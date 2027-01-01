# SPDX-License-Identifier: Apache-2.0
"""R40 readers operate only after earlier independent proof families abstain.

All applicable new witnesses must agree on the unique candidate. No prior
answer, item identity, category, reference answer or scorer is available.
"""
import re
from mmlu_r37n_numeric_guard import safe_numeric_text
from mmlu_r40_logic_natural import infer as class_logic
from mmlu_r40_logic_prose import infer as sentence_logic
from mmlu_r40q_registry import infer as quantities
from mmlu_r40k_natural import infer as knowledge

def infer(question,choices,*,numeric_only=False):
    if not safe_numeric_text(question,choices):return None
    readers=(quantities,) if numeric_only else (quantities,class_logic,sentence_logic,knowledge)
    hits=[]
    failed=False
    for method in readers:
        try:
            witness=method(question,choices)
        except (ValueError,TypeError,ArithmeticError,IndexError,KeyError,re.error):
            failed=True
            continue
        if witness is not None:
            if len(witness)!=4 or type(witness[0]) is not int or not 0<=witness[0]<len(choices):
                return None
            hits.append(witness)
    if not hits:
        # Fill only genuine non-application of old readers, never an error
        # or a witness discovered only after reversing the alternatives.
        if failed:
            return None
        from mmlu_r41_registry import infer as later
        witness=later(question, choices, numeric_only=numeric_only)
        if witness is None:
            return None
        for method in readers:
            try:
                if method(question,tuple(reversed(choices))) is not None:
                    return None
            except (ValueError,TypeError,ArithmeticError,IndexError,KeyError,re.error):
                return None
        return witness
    if len({w[0] for w in hits})!=1:return None
    return hits[0]
