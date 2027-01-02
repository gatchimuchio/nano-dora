# SPDX-License-Identifier: Apache-2.0
"""Natural-language inverse operations reused across authored quantitative laws."""
import re
from functools import lru_cache
from mmlu_r46_quantitative_catalog import MODELS
from mmlu_r45_quantitative_core import _splits,_states
from mmlu_r40q_natural import target_roles,observation_sets,bind
from mmlu_r37n_numeric_guard import safe_numeric_text
from mmlu_r46_inverse_core import inverse

@lru_cache(maxsize=1)
def _role_index():
    return tuple((m,tuple((k,re.compile(r"^(?:(?:the|its|a|an)\s+)*(?:"+m.family.roles[k].names+r")(?=\s|$)",re.I)) for k in m.inputs)) for m in MODELS)

def infer(question,choices,*,numeric_only=False):
    if not isinstance(question,str) or len(question)>5000 or not isinstance(choices,(list,tuple)) or not 2<=len(choices)<=26 or not safe_numeric_text(question,choices):
        return None
    try:
        found=[]
        for state,target in _splits(question):
            for model,patterns in _role_index():
                if not any(p.match(target.strip()) for _,p in patterns):continue
                targets=target_roles(target,model.family)
                if len(targets)!=1 or targets[0][0] not in model.inputs:continue
                missing,unit=targets[0]
                for body in _states(state,model):
                    for obs in observation_sets(body,model.family):
                        if set(dict(obs))!=(set(model.inputs)-{missing})|{"out"}:continue
                        row=(model,missing,unit,obs)
                        if row not in found:found.append(row)
        if len(found)!=1:return None
        model,missing,unit,obs=found[0]
        value=inverse(model,missing,dict(obs))
        if value is None:return None
        i=bind(value,model.family.roles[missing],unit,choices,False)
        if i is None:return None
        return i,"r46_inverse_"+model.name+"_"+missing,(
            "scope="+model.name+"; equation out="+model.formula+"; observations="+repr(obs)+
            "; missing="+missing+"; guard="+model.constraint+"; all supported real roots checked; derived="+str(value)),str(value)
    except (ValueError,ArithmeticError,TypeError,KeyError,IndexError,RecursionError,re.error):
        return None
