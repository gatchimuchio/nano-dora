# SPDX-License-Identifier: Apache-2.0
"""Calculate equilibrium acid/base fractions and infinitesimal base-equivalent buffer capacity."""
from mmlu_r36q_support import *
def calc(C,K,H):
    positive(C,K,H);a=C*H/(K+H);b=C-a
    return a,b,b/a,math.log(10)*C*float(K*H/(K+H)**2)
MODELS=(model('ideal monoprotic weak acid conjugate base equilibrium neglecting solvent ionization for differential buffer capacity',{'C':scalar('total analytical buffer concentration'),'K':scalar('acid equilibrium constant'),'H':scalar('hydrogen ion concentration')},'weak_buffer_differential_capacity','Calculate equilibrium acid/base fractions and infinitesimal base-equivalent buffer capacity.',calc,
(('undissociated acid concentration', 'number', False), ('conjugate base concentration', 'number', False), ('base to acid concentration ratio', 'number', False), ('differential buffer capacity per ph unit', 'number', True))),)
def infer(question,choices):return infer_models(question,choices,MODELS)
