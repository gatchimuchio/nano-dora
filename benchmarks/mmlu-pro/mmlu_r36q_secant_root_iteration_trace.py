# SPDX-License-Identifier: Apache-2.0
"""Iterate secant formula using exact rational arithmetic without claiming convergence."""
from mmlu_r36q_support import *
def calc(a,b,c,x,y,n):
    if not a:raise ValueError("quadratic")
    n=integer(n,1,20)
    f=lambda x:bounded(a*x*x+b*x+c)
    z=[]
    for _ in range(n):
        u,v=f(x),f(y)
        if x==y or v==u:raise ValueError("undefined secant update")
        x,y=y,bounded(y-v*(y-x)/(v-u));z.append(y)
    return tuple(z),y,f(y)
MODELS=(model('secant root finding for explicit quadratic polynomial with fixed number of steps',{'a':scalar('quadratic coefficient'),'b':scalar('linear coefficient'),'c':scalar('constant coefficient'),'x':scalar('earlier starting coordinate'),'y':scalar('later starting coordinate'),'n':scalar('secant step count')},'secant_root_iteration_trace','Iterate secant formula using exact rational arithmetic without claiming convergence.',calc,
(('computed secant iterate vector', 'vector', False), ('latest root approximation', 'number', False), ('latest polynomial residual', 'number', False))),)
def infer(question,choices):return infer_models(question,choices,MODELS)
