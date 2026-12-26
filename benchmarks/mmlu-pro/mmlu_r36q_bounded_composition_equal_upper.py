# SPDX-License-Identifier: Apache-2.0
"""Count bounded ordered compositions with inclusion-exclusion and compare unrestricted stars and bars."""
from mmlu_r36q_support import *
def calc(n,s,u):
    n=integer(n,1,100);s=integer(s,0,5000);u=integer(u,0,5000)
    a=math.comb(s+n-1,n-1);b=sum((-1)**j*math.comb(n,j)*math.comb(s-j*(u+1)+n-1,n-1) for j in range(min(n,s//(u+1))+1))
    return a,b,a-b
MODELS=(model('ordered nonnegative integer composition with equal finite component upper bound',{'n':scalar('component count'),'s':scalar('target component sum'),'u':scalar('uniform upper bound')},'bounded_composition_equal_upper','Count bounded ordered compositions with inclusion-exclusion and compare unrestricted stars and bars.',calc,
(('unrestricted ordered composition count', 'number', False), ('bounded ordered composition count', 'number', False), ('excluded composition count', 'number', False))),)
def infer(question,choices):return infer_models(question,choices,MODELS)
