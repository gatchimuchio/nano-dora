# SPDX-License-Identifier: Apache-2.0
"""Separate volume-driven budget difference from actual spending variance under linear cost assumptions."""
from mmlu_r35q_support import *
def calc(F0,v,p,a,C):
    nonnegative(F0,v,p,a,C);B=F0+v*p;X=F0+v*a
    return B,X,X-B,C-X,C-B
MODELS=(model('abstract flexible budget cost centre with fixed rate variable cost and specified planned actual volumes',{'F0':scalar('planned fixed budget cost currency'),'v':scalar('standard variable cost per unit'),'p':scalar('planned production units'),'a':scalar('actual production units'),'C':scalar('actual total cost currency')},'flexible_budget_cost_variance','Separate volume-driven budget difference from actual spending variance under linear cost assumptions.',calc,
(('static budget total cost currency', 'number', False), ('flexible budget total cost currency', 'number', False), ('activity driven budget cost difference currency', 'number', False), ('spending cost variance actual less flexible budget', 'number', False), ('total cost variance actual less static budget', 'number', False))),)
def infer(question,choices):return infer_models(question,choices,MODELS)
