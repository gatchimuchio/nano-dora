# SPDX-License-Identifier: Apache-2.0
"""R39 complete-observation numerical declarations with bounded outputs."""
from mmlu_r38q_support import *
from mmlu_r37q_support import _bound_output
from mmlu_r31q_support import R31Output

def declare(context,fields,law,trace,fn,outputs):
    def select(i):
        def selected(**k):
            v=fn(**k)[i]
            if v is None:raise ValueError("requested output is undefined")
            _bound_output(v)
            return v
        return selected
    normalized={}
    for i,output in enumerate(outputs):
        key,kind,approx=(output,"number",False) if isinstance(output,str) else output
        if key in normalized:raise ValueError("duplicate target")
        normalized[key]=R31Output("r39_"+law+"_"+str(i),trace,select(i),kind,(),approx)
    return Model(context,fields,normalized)

def vector(name):return V(name)
def vv(name):return (name,"vector",False)
def approx(name):return (name,"number",True)
def ratio(name):return (name,"rate",False)

def binary(x):
    return integer(x,0,1)

def ascending_unique(v):
    if not v or any(x>=y for x,y in zip(v,v[1:])):raise ValueError("strict ascending sequence required")

def integral_vector(v,lo,hi):
    return tuple(integer(x,lo,hi) for x in v)
