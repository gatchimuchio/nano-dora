# SPDX-License-Identifier: Apache-2.0
"""Solve linear aggregate expenditure equilibrium and spending and lump sum tax multipliers."""
from mmlu_r36q_support import *
def calc(C,I,G,X,c,t,m):
    nonnegative(C,I,G,X);probability(c,t,m);z=c*(1-t)-m;positive(1-z);a=C+I+G+X;Y=a/(1-z)
    return z,1/(1-z),Y,-c/(1-z),m*Y
MODELS=(model('fixed price keynesian cross with proportional income taxes marginal imports and autonomous expenditures',{'C':scalar('autonomous consumption'),'I':scalar('autonomous investment'),'G':scalar('government purchases'),'X':scalar('autonomous exports'),'c':rate('marginal propensity to consume'),'t':rate('marginal income tax rate'),'m':rate('marginal import propensity')},'open_economy_keynesian_multiplier','Solve linear aggregate expenditure equilibrium and spending and lump sum tax multipliers.',calc,
(('induced expenditure slope', 'number', False), ('autonomous spending multiplier', 'number', False), ('equilibrium income', 'number', False), ('lump sum tax multiplier', 'number', False), ('equilibrium imports', 'number', False))),)
def infer(question,choices):return infer_models(question,choices,MODELS)
