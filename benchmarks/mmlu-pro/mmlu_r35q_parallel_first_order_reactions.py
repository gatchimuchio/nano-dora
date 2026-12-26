# SPDX-License-Identifier: Apache-2.0
"""Total rate sums the pathways; product fractions are determined by competing rate constants."""
from mmlu_r35q_support import *
def calc(A,k,h,t):
    positive(A,k,h);nonnegative(t);r=k+h;v=float(A)*math.exp(-float(r*t));z=float(A)-v
    return r,k/r,v,z*float(k/r),z*float(h/r)
MODELS=(model('single reactant undergoing two independent competing irreversible first order pathways',{'A':scalar('initial reactant amount moles'),'k':scalar('first channel rate constant per second'),'h':scalar('second channel rate constant per second'),'t':scalar('elapsed seconds')},'parallel_first_order_reactions','Total rate sums the pathways; product fractions are determined by competing rate constants.',calc,
(('total reactant loss rate constant per second', 'number', False), ('asymptotic first product fraction', 'rate', False), ('remaining reactant moles', 'number', True), ('first product moles', 'number', True), ('second product moles', 'number', True))),)
def infer(question,choices):return infer_models(question,choices,MODELS)
