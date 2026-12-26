# SPDX-License-Identifier: Apache-2.0
"""Bounded nonnegative solutions of a two-variable positive linear equation."""
from mmlu_r33q_support import *
def calc(a,b,c):
    a,b,c=integer(a,1,10**7),integer(b,1,10**7),integer(c,0,10**8)
    if c//a>100000:raise ValueError("enumeration budget")
    pts=[(x,(c-a*x)//b) for x in range(c//a+1) if (c-a*x)%b==0]
    if not pts:raise ValueError("infeasible")
    return len(pts),max(x for x,y in pts),max(y for x,y in pts),min(x+y for x,y in pts),max(x+y for x,y in pts)
MODELS=(model('nonnegative integer solutions of a times x plus b times y equals c',{"a":scalar("coefficient a"),"b":scalar("coefficient b"),"c":scalar("constant c")},'nonnegative_diophantine','Bounded nonnegative solutions of a two-variable positive linear equation.',calc,
(('number of nonnegative solutions', 'number', False), ('maximum x', 'number', False), ('maximum y', 'number', False), ('minimum x plus y', 'number', False), ('maximum x plus y', 'number', False))),)
def infer(question,choices):return infer_models(question,choices,MODELS)
