# SPDX-License-Identifier: Apache-2.0
"""R38 deterministic model declarations; no answer-dependent model arithmetic."""
from mmlu_r37q_support import *
from mmlu_r31q_support import R31Output
from mmlu_r37q_support import _bound_output

def declare(context,fields,law,trace,fn,outputs):
    """Each observation is typed; each output has an explicit independent purpose."""
    def select(i):
        def selected(**k):
            value=fn(**k)[i]
            _bound_output(value)
            return value
        return selected
    normalized={}
    for i,output in enumerate(outputs):
        if isinstance(output,str):
            key,kind,approx,units=output,"number",False,()
        else:
            key,kind=output[:2]
            approx=output[2] if len(output)>2 else False
            units=output[3] if len(output)>3 else ()
        # Names of intrinsically dimensionless proportional outputs are
        # explicit model metadata; permit literal % as well as a fraction.
        if kind=="number" and ("probability" in key or "proportion" in key or
             key.endswith((" fraction"," efficiency"," reflectance"," transmittance"," accuracy"))) and "variance" not in key:
            kind="rate"
        if key in normalized:raise ValueError("duplicate target")
        normalized[key]=R31Output("r38_"+law+"_"+str(i),trace,select(i),kind,tuple(units),approx)
    return Model(context,fields,normalized)

def S(s):return scalar(s)
def V(s):return vec(s)
def Mx(s):return mat(s)
def U(s,*units):return unit(s,*units)
def rate_fraction(s):return rate(s)
def between(x,a,b):
    if not a<=x<=b:raise ValueError("value outside domain")
    return x

def same_length(*arrays):
    matching(*arrays)

def pow_bounded(x,n,lim=60):
    n=integer(n,0,lim)
    return bounded(x**n)

def sum_int(v):
    return sum(int(x) for x in v)

def nz(*values):
    if any(not x for x in values):raise ValueError("zero denominator")
