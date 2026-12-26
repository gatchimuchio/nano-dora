# SPDX-License-Identifier: Apache-2.0
"""Calculate superposed squared amplitude and incoherent baseline plus interference term."""
from mmlu_r37q_support import *
def calc(a,b,c):
    nonnegative(a,b)
    if not -1<=c<=1 or not a+b:raise ValueError("phase cosine or amplitudes")
    base=a*a+b*b;cross=2*a*b*c
    return base, cross,base+cross,(base+cross)/base
MODELS=(model('two coherent real amplitude waves with stipulated cosine of phase difference',{'a':scalar('first nonnegative amplitude'),'b':scalar('second nonnegative amplitude'),'c':scalar('cosine of phase difference')},'coherent_dual_wave_phasor','Calculate superposed squared amplitude and incoherent baseline plus interference term.',calc,(('incoherent squared amplitude sum', 'number', False), ('interference cross term', 'number', False), ('resultant squared amplitude', 'number', False), ('resultant to incoherent intensity ratio', 'number', False))),)
def infer(question,choices):return infer_models(question,choices,MODELS)
