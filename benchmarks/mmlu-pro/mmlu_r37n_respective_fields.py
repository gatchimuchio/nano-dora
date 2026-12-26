# SPDX-License-Identifier: Apache-2.0
"""Ordered field-value pairing extended to R35 models."""
import re
from mmlu_r32n_model_respectively import observe
from mmlu_r37n_model_compiler import MODELS
def infer(q,choices):
    if len(q)>4000 or "respectively" not in q.lower():return None
    raw=" ".join(q.strip().rstrip("?.").split())
    try:
        rows=[r for m in MODELS if (r:=observe(raw,m)) is not None]
        if len(rows)!=1:return None
        vs,out=rows[0];p=out.bind(vs,choices)
        if p:return p[0],"r37_respective_"+p[1],f"ordered observations {sorted(vs.items())}; {p[2]}",p[3]
    except (ValueError,ArithmeticError,TypeError,KeyError,IndexError,re.error):return None
    return None
