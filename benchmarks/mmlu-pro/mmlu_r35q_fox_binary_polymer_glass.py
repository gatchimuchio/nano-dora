# SPDX-License-Identifier: Apache-2.0
"""Mass fraction weighted inverse glass transition temperatures determine blend glass transition."""
from mmlu_r35q_support import *
def calc(w,a,b,m):
    probability(w);positive(a,b,m);z=w/a+(1-w)/b;T=1/z
    return T,w*m,(1-w)*m,T-a,b-T
MODELS=(model('miscible ideal binary polymer blend obeying fox inverse kelvin glass transition approximation',{'w':rate('first component mass fraction'),'a':scalar('first pure polymer glass transition kelvin'),'b':scalar('second pure polymer glass transition kelvin'),'m':scalar('total blend mass grams')},'fox_binary_polymer_glass','Mass fraction weighted inverse glass transition temperatures determine blend glass transition.',calc,
(('fox blend glass transition kelvin', 'number', False), ('first polymer mass grams', 'number', False), ('second polymer mass grams', 'number', False), ('blend transition minus first polymer transition kelvin', 'number', False), ('second polymer transition minus blend transition kelvin', 'number', False))),)
def infer(question,choices):return infer_models(question,choices,MODELS)
