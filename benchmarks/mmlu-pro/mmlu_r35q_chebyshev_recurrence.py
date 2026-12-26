# SPDX-License-Identifier: Apache-2.0
"""Evaluate Chebyshev T and U recurrences and derivative at interior x."""
from mmlu_r35q_support import *
def calc(n,x):
    n=integer(n,1,100)
    if not -1<x<1:raise ValueError("interior")
    a,b=F(1),x
    for k in range(1,n):a,b=b,2*x*b-a
    u,v=F(0),F(1)
    for k in range(1,n):u,v=v,2*x*v-u
    return b,a,2*x*b-a,n*v,n*n
MODELS=(model('first kind chebyshev polynomial interior evaluation with recurrence',{'n':scalar('positive polynomial degree'),'x':scalar('evaluation coordinate')},'chebyshev_recurrence','Evaluate Chebyshev T and U recurrences and derivative at interior x.',calc,
(('degree n first kind value', 'number', False), ('degree n minus one first kind value', 'number', False), ('degree n plus one first kind value', 'number', False), ('derivative at evaluation coordinate', 'number', False), ('derivative at coordinate one', 'number', False))),)
def infer(question,choices):return infer_models(question,choices,MODELS)
