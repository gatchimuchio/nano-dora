# SPDX-License-Identifier: Apache-2.0
"""Equal-rate consecutive integrated kinetic solution is A exp(-kt), B kt exp(-kt), C by conservation."""
from mmlu_r35q_support import *
def calc(A,k,t):
    positive(A,k);nonnegative(t);z=float(k*t);a=float(A)*math.exp(-z);b=z*a
    return a,b,float(A)-a-b,1/k,float(A)/math.e
MODELS=(model('irreversible consecutive first order three species reaction with equal rate constants and initially pure reactant',{'A':scalar('initial reactant amount moles'),'k':scalar('common first order rate constant per second'),'t':scalar('elapsed seconds')},'consecutive_equal_first_order','Equal-rate consecutive integrated kinetic solution is A exp(-kt), B kt exp(-kt), C by conservation.',calc,
(('remaining initial reactant moles', 'number', True), ('intermediate product moles', 'number', True), ('final product moles', 'number', True), ('time of peak intermediate abundance seconds', 'number', False), ('peak intermediate amount moles', 'number', True))),)
def infer(question,choices):return infer_models(question,choices,MODELS)
