# SPDX-License-Identifier: Apache-2.0
"""Use midpoint-normalized proportional changes and retain signed elasticity."""
from mmlu_r37q_support import *
def calc(p1,p2,q1,q2):
    positive(p1,p2,q1,q2)
    if p1==p2:raise ValueError("nonzero price change")
    dp=2*(p2-p1)/(p1+p2);dq=2*(q2-q1)/(q1+q2)
    return dp,dq,dq/dp,p2*q2-p1*q1
MODELS=(model('two positive price quantity observations using symmetric midpoint arc elasticity convention',{'p1':scalar('initial positive price'),'p2':scalar('final positive price'),'q1':scalar('initial positive quantity'),'q2':scalar('final positive quantity')},'midpoint_arc_price_elasticity','Use midpoint-normalized proportional changes and retain signed elasticity.',calc,(('signed midpoint price change fraction', 'number', False), ('signed midpoint quantity change fraction', 'number', False), ('signed arc demand elasticity', 'number', False), ('signed total expenditure change', 'number', False))),)
def infer(question,choices):return infer_models(question,choices,MODELS)
