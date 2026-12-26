# SPDX-License-Identifier: Apache-2.0
"""Compute dc shunt current, back emf, converted power and shaft output with no omitted electrical losses."""
from mmlu_r36q_support import *
def calc(V,Ra,Rf,Ia,l):
    positive(V,Ra,Rf,Ia);nonnegative(l);E=V-Ia*Ra;p=E*Ia
    if E<=0 or l>=p:raise ValueError("motoring operating range")
    f=V/Rf;inp=V*(Ia+f);o=p-l
    return f,Ia+f,E,p,o,o/inp
MODELS=(model('steady dc shunt motor with constant supply voltage armature and field resistances and explicit rotational power losses',{'V':scalar('terminal voltage volts'),'Ra':scalar('armature resistance ohms'),'Rf':scalar('shunt field resistance ohms'),'Ia':scalar('armature current amperes'),'l':scalar('rotational power loss watts')},'dc_shunt_motor_power_flow','Compute dc shunt current, back emf, converted power and shaft output with no omitted electrical losses.',calc,
(('field winding current amperes', 'number', False), ('supply current amperes', 'number', False), ('back electromotive force volts', 'number', False), ('electromagnetic converted power watts', 'number', False), ('shaft output power watts', 'number', False), ('overall efficiency', 'rate', False))),)
def infer(question,choices):return infer_models(question,choices,MODELS)
