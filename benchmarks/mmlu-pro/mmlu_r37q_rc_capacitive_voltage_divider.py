# SPDX-License-Identifier: Apache-2.0
"""Use series reciprocal capacitance, common charge and per-capacitor field energy."""
from mmlu_r37q_support import *
def calc(c,v0):
    positive(*c,v0)
    if not c:raise ValueError("capacitors")
    ce=1/sum(1/x for x in c);q=ce*v0;u=tuple(q/x for x in c)
    return ce,q,u,ce*v0*v0/2
MODELS=(model('ideal series capacitive divider with initially zero charge and common final charge after dc charging',{'c':vec('positive capacitance vector'),'v0':scalar('positive total final applied voltage')},'rc_capacitive_voltage_divider','Use series reciprocal capacitance, common charge and per-capacitor field energy.',calc,(('equivalent series capacitance', 'number', False), ('common charge magnitude', 'number', False), ('voltage drop vector', 'vector', False), ('total stored electric energy', 'number', False))),)
def infer(question,choices):return infer_models(question,choices,MODELS)
