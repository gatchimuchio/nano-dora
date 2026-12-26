# SPDX-License-Identifier: Apache-2.0
"""Formal equivalence, negation, entailment and truth-table classification."""
import re
from mmlu_r31n_logic_ast import parse,truth,worlds,variables
from mmlu_model_support import clean,result
def infer(q,choices):
    q=" ".join(q.strip().rstrip("?.").split())
    m=re.fullmatch(r"(?:which(?: of the following)?(?: (?:formula|proposition|expression|statement))? (?:is|are) (?:logically )?(equivalent to|the negation of|entailed by|inconsistent with))[: ]+(.+)",q,re.I)
    try:
        if m:
            a=parse(m[2]);cs=tuple(parse(c) for c in choices)
            if a is None or None in cs or a[0] in ("var","const") and all(c[0]=="var" for c in cs):return None
            ws=worlds((a,*cs));av=[truth(a,w) for w in ws];mode=m[1].lower();hits=[]
            for i,c in enumerate(cs):
                bv=[truth(c,w) for w in ws]
                ok=av==bv if mode=="equivalent to" else all(x!=y for x,y in zip(av,bv)) if mode=="the negation of" else all(not x or y for x,y in zip(av,bv)) if mode=="entailed by" else not any(x and y for x,y in zip(av,bv))
                if ok:hits.append(i)
            if len(hits)==1:return hits[0],"r31_symbolic_formula_relation",f"{mode}; all {len(ws)} complete valuations",repr(cs[hits[0]])
        m=re.fullmatch(r"which(?: of the following)?(?: (?:formula|proposition|expression|statement))? is (?:a |an )?(tautology|contradiction|contingency|satisfiable formula)",q,re.I)
        if m:
            cs=tuple(parse(c) for c in choices)
            if None in cs:return None
            hits=[];mode=m[1].lower()
            for i,c in enumerate(cs):
                v=[truth(c,w) for w in worlds((c,))]
                ok=all(v) if mode=="tautology" else not any(v) if mode=="contradiction" else any(v) and not all(v) if mode=="contingency" else any(v)
                if ok:hits.append(i)
            if len(hits)==1:return hits[0],"r31_symbolic_formula_class",f"exhaustive valuation: {mode}",repr(cs[hits[0]])
        m=re.fullmatch(r"how many (?:truth assignments|valuations|models|rows of the truth table) (?:satisfy|make true)[: ]+(.+)",q,re.I)
        if m and (t:=parse(m[1])):
            ws=worlds((t,));return result("r31_symbolic_model_count",f"all {len(ws)} assignments",sum(truth(t,w) for w in ws),choices)
    except (ValueError,ArithmeticError,KeyError):return None
    return None
