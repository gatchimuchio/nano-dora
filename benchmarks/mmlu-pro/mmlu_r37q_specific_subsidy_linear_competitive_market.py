# SPDX-License-Identifier: Apache-2.0
"""Solve wedge equilibrium, then derive total subsidy and welfare distortion relative to equilibrium without subsidy."""
from mmlu_r37q_support import *
def calc(a,b,c,d,t):
    positive(b,d,a-c);nonnegative(c,t);q=(a-c+t)/(b+d);p=a-b*q;nonnegative(p);q0=(a-c)/(b+d)
    return q,p,p+t,t*q,t*(q-q0)/2
MODELS=(model('competitive market with linear inverse demand and inverse supply and uniform per unit seller subsidy',{'a':scalar('inverse demand intercept'),'b':scalar('positive inverse demand slope magnitude'),'c':scalar('inverse supply intercept'),'d':scalar('positive inverse supply slope'),'t':scalar('nonnegative per unit subsidy')},'specific_subsidy_linear_competitive_market','Solve wedge equilibrium, then derive total subsidy and welfare distortion relative to equilibrium without subsidy.',calc,(('subsidized equilibrium quantity', 'number', False), ('buyer market price', 'number', False), ('seller total price including subsidy', 'number', False), ('total subsidy expenditure', 'number', False), ('deadweight loss magnitude', 'number', False))),)
def infer(question,choices):return infer_models(question,choices,MODELS)
