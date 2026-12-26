# SPDX-License-Identifier: Apache-2.0
"""Solve three moment equations for weights and derive the implied cubic moment."""
from mmlu_r37q_support import *
def calc(x,u):
    if len(x)!=3 or len(u)!=3:raise ValueError("three nodes")
    distinct(x)
    w=solve_linear(tuple(tuple(t**j for t in x) for j in range(3)),u)
    return w,sum(w),sum(a*t**3 for a,t in zip(w,x)),sum(a*t**4 for a,t in zip(w,x))
MODELS=(model('three distinct sample locations with exact polynomial moment quadrature',{'x':vec('node locations vector'),'u':vec('moments of powers zero through two')},'vandermonde_moment_quadrature','Solve three moment equations for weights and derive the implied cubic moment.',calc,(('quadrature weight vector', 'vector', False), ('weight sum', 'number', False), ('implied third moment', 'number', False), ('implied fourth moment', 'number', False))),)
def infer(question,choices):return infer_models(question,choices,MODELS)
