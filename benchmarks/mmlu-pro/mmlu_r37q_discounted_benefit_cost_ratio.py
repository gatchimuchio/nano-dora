# SPDX-License-Identifier: Apache-2.0
"""Discount benefits and costs separately and compute ratio, net value and present-value cost."""
from mmlu_r37q_support import *
def calc(b,c,r0):
    matching(b,c);nonnegative(*b,*c);positive(1+r0)
    B=sum(x/(1+r0)**i for i,x in enumerate(b));C=sum(x/(1+r0)**i for i,x in enumerate(c));positive(C)
    return B,C,B-C,B/C
MODELS=(model('independent project discounted benefit and cost sequences at stipulated per period discount rate',{'b':vec('benefit cash flow vector starting period zero'),'c':vec('cost cash flow vector starting period zero'),'r0':scalar('period discount rate')},'discounted_benefit_cost_ratio','Discount benefits and costs separately and compute ratio, net value and present-value cost.',calc,(('present value of benefits', 'number', False), ('present value of costs', 'number', False), ('net present benefit', 'number', False), ('benefit cost ratio', 'number', False))),)
def infer(question,choices):return infer_models(question,choices,MODELS)
