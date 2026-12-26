# SPDX-License-Identifier: Apache-2.0
"""Profit maximizing markup under smooth isoelastic demand with elasticity magnitude above one."""
from mmlu_r35q_support import *
def calc(A,e,c):
    positive(A,c);e=integer(e,2,10);p=F(e,e-1)*c;Q=A/p**e
    return p,Q,p*Q,(p-c)*Q,(p-c)/p
MODELS=(model('abstract unconstrained single product monopoly with integer constant elasticity demand and constant marginal cost',{'A':scalar('demand scale coefficient'),'e':scalar('absolute integer price elasticity'),'c':scalar('constant marginal cost currency per unit')},'isoelastic_monopoly_constant_cost','Profit maximizing markup under smooth isoelastic demand with elasticity magnitude above one.',calc,
(('profit maximizing unit price', 'number', False), ('profit maximizing quantity', 'number', False), ('total revenue', 'number', False), ('producer surplus excluding fixed cost', 'number', False), ('lerner price cost index', 'rate', False))),)
def infer(question,choices):return infer_models(question,choices,MODELS)
