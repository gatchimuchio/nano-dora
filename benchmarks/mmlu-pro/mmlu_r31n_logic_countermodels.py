# SPDX-License-Identifier: Apache-2.0
"""Complete premise models: consequences and countermodels."""
import re
from mmlu_r31n_logic_ast import parse,formulas,variables,worlds,truth,valuation
from mmlu_model_support import clean
def infer(q,choices):
    q=" ".join(q.strip().rstrip("?.").split())
    m=re.fullmatch(r"(?:given(?: the following)? premises|premises|assumptions)\s*:\s*(.+?)[.]\s*which(?: one)?(?: of the following)?(?: (?:formula|proposition|conclusion|statement))? (must follow|follows logically|is entailed|must be true|could be true|cannot be true|must be false)",q,re.I)
    try:
        if m:
            ps=formulas(m[1]);cs=tuple(parse(c) for c in choices)
            if not ps or None in cs:return None
            ws=[w for w in worlds((*ps,*cs)) if all(truth(p,w) for p in ps)]
            if not ws:return None
            mode=m[2].lower();hits=[]
            for i,c in enumerate(cs):
                v=[truth(c,w) for w in ws]
                ok=any(v) if mode=="could be true" else not any(v) if mode in ("cannot be true","must be false") else all(v)
                if ok:hits.append(i)
            if len(hits)==1:return hits[0],"r31_symbolic_premise_entailment",f"{len(ws)} admissible complete valuations",repr(cs[hits[0]])
        m=re.fullmatch(r"premises\s*:\s*(.+?)[.]\s*conclusion\s*:\s*(.+?)[.]\s*(?:which(?: of the following)?(?: valuation|assignment|interpretation)? (?:is|gives) (?:a )?(counterexample|countermodel)|is (?:the|this) argument (valid|deductively valid))",q,re.I)
        if m:
            ps=formulas(m[1]);t=parse(m[2])
            if not ps or t is None:return None
            ns=set().union(*(variables(p) for p in (*ps,t)))
            ms=[w for w in worlds((*ps,t)) if all(truth(p,w) for p in ps) and not truth(t,w)]
            if m[3]:
                if not ms:return None
                hits=[]
                for i,c in enumerate(choices):
                    z=valuation(c)
                    if z is None or set(z)!=ns:continue
                    if z in ms:hits.append(i)
                if len(hits)==1:return hits[0],"r31_symbolic_countermodel",f"{len(ms)} premise-true conclusion-false models",repr(sorted(valuation(choices[hits[0]]).items()))
            else:
                wanted={"yes","valid","deductively valid"} if not ms else {"no","invalid","deductively invalid"}
                hits=[i for i,c in enumerate(choices) if clean(c) in wanted]
                if len(hits)==1:return hits[0],"r31_symbolic_validity",f"countermodel count {len(ms)}","valid" if not ms else "invalid"
    except (ValueError,ArithmeticError,KeyError):return None
    return None
