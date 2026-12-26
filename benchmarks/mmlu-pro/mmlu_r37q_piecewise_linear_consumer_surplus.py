# SPDX-License-Identifier: Apache-2.0
"""Use nonnegative demand quantity and triangle consumer surplus given actual market price."""
from mmlu_r37q_support import *
def calc(a,b,p):
    positive(a,b,p);nonnegative(a-p);q=(a-p)/b
    return q,p*q,(a-p)*q/2,(a+p)*q/2
MODELS=(model('competitive market with inverse linear demand intercept and slope and a stipulated positive market price',{'a':scalar('inverse demand price intercept'),'b':scalar('positive inverse demand slope magnitude'),'p':scalar('positive market price')},'piecewise_linear_consumer_surplus','Use nonnegative demand quantity and triangle consumer surplus given actual market price.',calc,(('demanded quantity', 'number', False), ('market expenditure', 'number', False), ('consumer surplus', 'number', False), ('total gross willingness to pay', 'number', False))),)
def infer(question,choices):return infer_models(question,choices,MODELS)
