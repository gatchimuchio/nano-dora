# SPDX-License-Identifier: Apache-2.0
"""Vertically sum marginal benefit schedules, solve Samuelson allocation, and compute individual benefit contribution."""
from mmlu_r36q_support import *
def calc(a,b,c,d,k):
    positive(a,b,c,d,k);q=(a+c-k)/(b+d)
    if not 0<q<=min(a/b,c/d):raise ValueError("nonnegative marginal benefits")
    u=a-b*q;v=c-d*q;w=(a+c-k)*q-(b+d)*q*q/2
    return q,u,v,w
MODELS=(model('nonrival public good with two linear marginal benefit schedules and constant marginal cost with interior solution',{'a':scalar('first marginal benefit intercept'),'b':scalar('first marginal benefit slope magnitude'),'c':scalar('second marginal benefit intercept'),'d':scalar('second marginal benefit slope magnitude'),'k':scalar('constant marginal resource cost')},'public_good_samuelson_linear_marginal','Vertically sum marginal benefit schedules, solve Samuelson allocation, and compute individual benefit contribution.',calc,
(('efficient public good quantity', 'number', False), ('first marginal benefit at optimum', 'number', False), ('second marginal benefit at optimum', 'number', False), ('total net social surplus', 'number', False))),)
def infer(question,choices):return infer_models(question,choices,MODELS)
