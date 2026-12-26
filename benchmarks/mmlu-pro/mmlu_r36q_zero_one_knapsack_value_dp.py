# SPDX-License-Identifier: Apache-2.0
"""Compute dynamic program over each item once and return optimal value frontier across capacities."""
from mmlu_r36q_support import *
def calc(w,v,c):
    matching(w,v);w=ints(w,1,1000);nonnegative(*v);c=integer(c,0,1000)
    d=[F(0)]*(c+1)
    for z,q in zip(w,v):
        for j in range(c,z-1,-1):d[j]=max(d[j],d[j-z]+q)
    return d[-1],tuple(d),next(i for i,x in enumerate(d) if x==d[-1])
MODELS=(model('zero one integer weight knapsack with finite capacity and nonnegative item values',{'w':vec('positive integer item weight vector'),'v':vec('nonnegative item value vector'),'c':scalar('integer knapsack capacity')},'zero_one_knapsack_value_dp','Compute dynamic program over each item once and return optimal value frontier across capacities.',calc,
(('maximum attainable item value', 'number', False), ('optimal value by capacity vector', 'vector', False), ('minimum capacity attaining optimum', 'number', False))),)
def infer(question,choices):return infer_models(question,choices,MODELS)
