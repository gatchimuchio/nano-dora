# SPDX-License-Identifier: Apache-2.0
"""Conserve total charge and derive final voltage, final energy and dissipated energy."""
from mmlu_r36q_support import *
def calc(C,D,u,v):
    positive(C,D);q=C*u+D*v;w=q/(C+D);a=(C*u*u+D*v*v)/2;b=(C+D)*w*w/2
    return q,w,a,b,a-b
MODELS=(model('two isolated capacitors connected positive to positive after initial independent charges with common polarity and resistive transient',{'C':scalar('first capacitance farads'),'D':scalar('second capacitance farads'),'u':scalar('first initial capacitor voltage volts'),'v':scalar('second initial capacitor voltage volts')},'capacitor_charge_sharing_loss','Conserve total charge and derive final voltage, final energy and dissipated energy.',calc,
(('conserved total charge coulombs', 'number', False), ('common final voltage volts', 'number', False), ('initial stored energy joules', 'number', False), ('final stored energy joules', 'number', False), ('dissipated energy joules', 'number', False))),)
def infer(question,choices):return infer_models(question,choices,MODELS)
