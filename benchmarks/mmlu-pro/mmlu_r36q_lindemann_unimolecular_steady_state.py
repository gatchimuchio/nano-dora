# SPDX-License-Identifier: Apache-2.0
"""Apply steady-state activated intermediate elimination and derive effective first-order coefficient."""
from mmlu_r36q_support import *
def calc(a,b,k,M,A):
    positive(a,b,k,M);nonnegative(A)
    I=a*M*A/(b*M+k);eff=a*M*k/(b*M+k)
    return I,eff,eff*A,a*k/b,k/b
MODELS=(model('abstract lindemann unimolecular reaction activation deactivation steady state with bath gas concentration',{'a':scalar('activation collision coefficient'),'b':scalar('deactivation collision coefficient'),'k':scalar('activated intermediate unimolecular coefficient'),'M':scalar('bath gas concentration'),'A':scalar('ground state reactant concentration')},'lindemann_unimolecular_steady_state','Apply steady-state activated intermediate elimination and derive effective first-order coefficient.',calc,
(('steady activated intermediate concentration', 'number', False), ('effective first order coefficient', 'number', False), ('product formation rate', 'number', False), ('high pressure first order limit coefficient', 'number', False), ('bath concentration at half saturation coefficient', 'number', False))),)
def infer(question,choices):return infer_models(question,choices,MODELS)
