# SPDX-License-Identifier: Apache-2.0
"""Consume newest lot quantities first and conserve value and remaining units."""
from mmlu_r37q_support import *
def calc(u,p,n0):
    matching(u,p);u=ints(u,1,1000000);nonnegative(*p);n0=integer(n0,0,sum(u));left=list(u);x=n0;cost=F(0)
    for i in reversed(range(len(u))):
        k=min(left[i],x);left[i]-=k;x-=k;cost+=k*p[i]
    return cost,tuple(left),dot(left,p),sum(left)
MODELS=(model('perpetual lifo costing of one existing inventory stack and a subsequent single issue',{'u':vec('positive lots quantities oldest to newest'),'p':vec('lot unit cost vector oldest to newest'),'n0':scalar('issued unit count')},'inventory_lifo_perpetual_stack','Consume newest lot quantities first and conserve value and remaining units.',calc,(('cost of goods issued', 'number', False), ('remaining lot quantities vector', 'vector', False), ('remaining inventory cost', 'number', False), ('remaining unit count', 'number', False))),)
def infer(question,choices):return infer_models(question,choices,MODELS)
