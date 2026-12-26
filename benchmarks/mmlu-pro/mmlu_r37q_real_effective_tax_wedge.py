# SPDX-License-Identifier: Apache-2.0
"""Distinguish employer cost and worker takehome using common stipulated bases."""
from mmlu_r37q_support import *
def calc(w,p,e,t):
    positive(w);nonnegative(p);probability(e,t)
    if e+t>1:raise ValueError("deductions exceed wage")
    cost=w*(1+p);net=w*(1-e-t)
    return cost,net,cost-net,(cost-net)/cost
MODELS=(model('abstract labor compensation with stipulated payroll fractions applied to gross wage and income tax fraction',{'w':scalar('gross wage'),'p':scalar('employer payroll fraction of gross wage'),'e':scalar('employee payroll fraction of gross wage'),'t':scalar('income tax fraction of gross wage')},'real_effective_tax_wedge','Distinguish employer cost and worker takehome using common stipulated bases.',calc,(('employer total labor cost', 'number', False), ('worker takehome compensation', 'number', False), ('total fiscal wedge amount', 'number', False), ('wedge fraction of employer cost', 'rate', False))),)
def infer(question,choices):return infer_models(question,choices,MODELS)
