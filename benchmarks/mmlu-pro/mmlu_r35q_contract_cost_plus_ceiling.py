# SPDX-License-Identifier: Apache-2.0
"""Calculate uncapped reimbursement, capped payment, retained margin, and contract shortfall using explicit ceiling."""
from mmlu_r35q_support import *
def calc(C,r,M,X):
    nonnegative(C,M,X);probability(r);u=C*(1+r);v=min(u,M)
    return u,v,u-v,v-C-X,v-C
MODELS=(model('abstract reimbursable cost plus fixed proportional markup agreement with total payment ceiling',{'C':scalar('reimbursable expenditure'),'r':rate('agreed markup fraction'),'M':scalar('maximum total payment ceiling'),'X':scalar('excluded contractor expenses')},'contract_cost_plus_ceiling','Calculate uncapped reimbursement, capped payment, retained margin, and contract shortfall using explicit ceiling.',calc,
(('uncapped contract reimbursement', 'number', False), ('capped total payment', 'number', False), ('ceiling related payment shortfall', 'number', False), ('actual retained net margin currency', 'number', False), ('eligible cost margin currency', 'number', False))),)
def infer(question,choices):return infer_models(question,choices,MODELS)
