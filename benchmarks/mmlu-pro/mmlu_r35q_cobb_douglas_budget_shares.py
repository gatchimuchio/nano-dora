# SPDX-License-Identifier: Apache-2.0
"""Utility maximizing expenditure shares equal exponents for an interior optimum."""
from mmlu_r35q_support import *
def calc(B,p,q,a):
    positive(B,p,q,a)
    if a>=1:raise ValueError("interior exponents")
    x=a*B/p;y=(1-a)*B/q
    return x,y,p*x,q*y
MODELS=(model('abstract consumer with normalized cobb douglas utility and positive fixed budget and prices',{'B':scalar('available budget currency'),'p':scalar('first good price currency per unit'),'q':scalar('second good price currency per unit'),'a':rate('first good utility exponent')},'cobb_douglas_budget_shares','Utility maximizing expenditure shares equal exponents for an interior optimum.',calc,
(('first good utility maximizing quantity', 'number', False), ('second good utility maximizing quantity', 'number', False), ('first good optimal expenditure', 'number', False), ('second good optimal expenditure', 'number', False))),)
def infer(question,choices):return infer_models(question,choices,MODELS)
