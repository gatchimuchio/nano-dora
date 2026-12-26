# SPDX-License-Identifier: Apache-2.0
"""Exact finite-set operations and cardinality from independently given sets."""
import re
from mmlu_model_support import clean,result
from mmlu_r32n_set_language import records,literal,eval_expr
def infer(q,choices):
    q=clean(q)
    m=re.fullmatch(r"(?:given|sets|let)\s*:?\s*(.+)[.;]\s*(?:what is|find|calculate|determine) (.+)",q)
    if not m:return None
    sets=records(m[1]);target=m[2]
    if not sets:return None
    def answer(expr,count=False,power=False):
        v=eval_expr(expr,sets)
        if v is None:return None
        if count or power:return result("r32_set_cardinality",f"exact finite set {sorted(v)}",2**len(v) if power else len(v),choices)
        hits=[i for i,c in enumerate(choices) if literal(clean(c))==v]
        if len(hits)==1:return hits[0],"r32_finite_set_operation",f"explicit membership operation {expr}",repr(sorted(v))
        return None
    x=re.fullmatch(r"(?:the )?(?:cardinality|size) of the power set of (.+)",target)
    if x:return answer(x[1],power=True)
    x=re.fullmatch(r"(?:the )?(?:cardinality|size|number of elements) of (.+)",target)
    if x:return answer(x[1],True)
    x=re.fullmatch(r"\|(.+)\|",target)
    if x:return answer(x[1],True)
    return answer(target)
