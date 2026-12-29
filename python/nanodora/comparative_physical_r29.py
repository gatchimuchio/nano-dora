# SPDX-License-Identifier: Apache-2.0
"""Compare two complete observations under one explicit physical model.

Re-evaluate the model independently at both states. A delta retains the
output's dimensions; ratios and relative changes are dimensionless. No
direction, held-constant variable or omitted observation is inferred.
"""
import math
import re
from functools import lru_cache
from .physics_model_support import R, admissible, exact_choice, parse_arguments, target_request
from .quantity_laws import _DIMLESS
from .scientific_prose_adapter import _compile
from .physical_model_registry import EXTENDED_SCALAR_MODELS_R29
from .extended_physical_support import _scope

@lru_cache(maxsize=1)
def _models():
    return tuple((m,_scope(m.headers)) for m in EXTENDED_SCALAR_MODELS_R29)

def _observations(s,model):
    p=parse_arguments(s,model.inputs)
    if p is not None:return p
    parsed=_compile(s,model)
    if parsed is None:return None
    # Preserve the canonical role and raw quantity; use the same original
    # typed parser as the forward reader, not any answer-derived state.
    return parse_arguments("; ".join(model.inputs[key].names[0]+"="+raw for key,raw,_ in parsed),model.inputs)

def _request(s):
    for mode,pattern in (
        ("ratio",r"(?:find|calculate|what is) (?:the )?ratio of (.+?) in (?:state )?B to (?:state )?A"),
        ("fractional_change",r"(?:find|calculate|what is) (?:the )?(?:relative|fractional) change in (.+?) from (?:state )?A to (?:state )?B"),
        ("percent_change",r"(?:find|calculate|what is) (?:the )?percentage change in (.+?) from (?:state )?A to (?:state )?B"),
        ("difference",r"(?:find|calculate|what is) (?:the )?(?:signed )?difference in (.+?) between (?:state )?B and (?:state )?A(?: in (.+))?"),
        ("difference",r"(?:find|calculate|what is) (?:the )?(?:signed )?change in (.+?) from (?:state )?A to (?:state )?B(?: in (.+))?"),
    ):
        m=re.fullmatch(pattern,s,re.I)
        if m:return mode,m[1],m[2] if len(m.groups())==2 else None
    return None

def find_comparative_physical_r29(question,choices):
    if not isinstance(question,str) or not 8<=len(question)<=8000:return ()
    m=re.fullmatch(r"(?:compare|comparison of) (?:two )?(?:physical )?(?:states|scenarios) (?:under|for|in) (.+?):\s*(?:state )?A:\s*(.+?)\s*;\s*(?:state )?B:\s*(.+?)\.\s*(.+)", " ".join(question.strip().rstrip("?. ").split()),re.I)
    if not m:return ()
    scope,sa,sb,goal=m.groups()
    req=_request(goal)
    if req is None:return ()
    mode,target,requested_unit=req
    recognized=[]
    for model,pat in _models():
        match=pat.match(scope+" ")
        if not match or match.end()!=len(scope):continue
        a,b=_observations(sa,model),_observations(sb,model)
        r=target_request(target+(" in "+requested_unit if requested_unit else ""),{k:v[0] for k,v in model.outputs.items()})
        if a is not None and b is not None and r is not None:recognized.append((model,a,b,r))
    if len(recognized)!=1:return ()
    model,a,b,(out,role,unit)=recognized[0]
    _,formula,op=model.outputs[out]
    try:
        av,bv=float(op(a[0])),float(op(b[0]))
        if not all(math.isfinite(x) and admissible(x,role.domain) for x in (av,bv)):return ()
        if mode=="difference":
            value=bv-av;answer_role=R(role.dimensions,role.si,"difference");display=unit
        else:
            if av==0:return ()
            value=bv/av if mode=="ratio" else (bv-av)/av
            # Values written as a % must mean percentage points of relative
            # change, whereas bare numeric values are percentages only when
            # the question explicitly requests percentage change.
            answer_role=R(_DIMLESS,"1","ratio");display=None
            if mode=="percent_change":
                value*=100
                choices=tuple(re.sub(r"\s*%\s*$","",c) for c in choices)
                answer_role=R(_DIMLESS,"%","percentage")
        idx=exact_choice(choices,value,answer_role,display)
        if idx is None:return ()
    except (ArithmeticError,ValueError,TypeError,KeyError,IndexError):return ()
    return ((idx,"r29_comparative_"+mode+":"+model.name+":"+out,value,answer_role.si,
             ("state A",*a[1],"state B",*b[1],"same model="+model.name,formula,
              f"A={av:.17g} {role.si}; B={bv:.17g} {role.si}",f"{mode}={value:.17g} {answer_role.si}")),)
