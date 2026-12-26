# SPDX-License-Identifier: Apache-2.0
"""R37 independent typed complete-observation model outputs."""
from mmlu_r36q_support import *
from mmlu_r31q_support import R31Output

def _bound_output(value):
    if isinstance(value,(tuple,list)):
        for element in value:_bound_output(element)
    elif isinstance(value,F):
        bounded(value)
    elif isinstance(value,float):
        if not math.isfinite(value):raise ValueError("finite output required")
    elif isinstance(value,int):
        if value.bit_length()>2048:raise ValueError("integer budget")

def model(context,fields,law,trace,fn,outputs):
    def select(i):
        def selected(**k):
            value=fn(**k)[i]
            _bound_output(value)
            return value
        return selected
    return Model(context,fields,{q:R31Output("r37_"+law+"_"+str(i),trace,select(i),kind,(),approx) for i,(q,kind,approx) in enumerate(outputs)})

def vector_matrix(v):
    return tuple((x,) for x in v)
