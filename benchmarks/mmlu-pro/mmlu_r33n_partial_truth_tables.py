# SPDX-License-Identifier: Apache-2.0
"""Complete the unspecified variables rather than treating them as false."""
import re
from mmlu_model_support import clean,result
from mmlu_r31n_logic_ast import parse,variables,truth,worlds,valuation
def infer(q,choices):
    q=clean(q)
    m=re.fullmatch(r"(?:formula|proposition)\s*:\s*(.+)[.;]\s*(?:partial valuation|given values|partial assignment)\s*:\s*(.+)[.;]\s*(.+)",q)
    if not m:return None
    t=parse(m[1]);fixed=valuation(m[2])
    if t is None or fixed is None or not set(fixed)<=variables(t):return None
    try:vs=[truth(t,w) for w in worlds((t,)) if all(w[k]==v for k,v in fixed.items())]
    except ValueError:return None
    if not vs:return None
    target=m[3]
    if target in ("how many completions make the formula true","how many truth assignments extending the partial valuation satisfy the formula"):
        return result("r33_partial_model_count",f"{len(vs)} extensions",sum(vs),choices)
    if target not in ("what is the truth status of the formula","is the formula necessarily true or false"):return None
    value="true" if all(vs) else "false" if not any(vs) else "undetermined"
    labels={"true":"true","necessarily true":"true","false":"false","necessarily false":"false","undetermined":"undetermined","cannot be determined":"undetermined","both possible":"undetermined"}
    hits=[i for i,c in enumerate(choices) if labels.get(clean(c))==value]
    if len(hits)==1:return hits[0],"r33_partial_valuation_status",f"{len(vs)} complete extensions",value
    return None
