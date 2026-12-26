# SPDX-License-Identifier: Apache-2.0
"""Integrate triangular distributed load and virtual unit-tip moment for displacement and rotation."""
from mmlu_r37q_support import *
def calc(L,w,E,I):
    positive(L,E,I);nonnegative(w);EI=E*I
    return w*L/2,w*L*L/6,w*L**3/(24*EI),w*L**4/(30*EI)
MODELS=(model('cantilever beam under triangular distributed load maximum at fixed root zero at free tip',{'L':scalar('beam length'),'w':scalar('root peak transverse load intensity'),'E':scalar('elastic modulus'),'I':scalar('second moment of area')},'cantilever_triangular_tip_zero_load','Integrate triangular distributed load and virtual unit-tip moment for displacement and rotation.',calc,(('root shear magnitude', 'number', False), ('root moment magnitude', 'number', False), ('free tip rotation magnitude', 'number', False), ('free tip deflection magnitude', 'number', False))),)
def infer(question,choices):return infer_models(question,choices,MODELS)
