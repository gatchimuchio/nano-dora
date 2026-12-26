# SPDX-License-Identifier: Apache-2.0
"""Solve exact closed-loop gain from resistive divider and finite open-loop amplification."""
from mmlu_r36q_support import *
def calc(A,Rf,Rg,v):
    positive(A,Rf,Rg);b=Rg/(Rf+Rg);g=A/(1+A*b);o=g*v
    return b,g,o,v-b*o,1/b
MODELS=(model('negative feedback noninverting op amp with finite positive constant open loop gain infinite input resistance and unsaturated output',{'A':scalar('positive open loop voltage gain'),'Rf':scalar('feedback resistance ohms'),'Rg':scalar('resistance from inverting node to ground ohms'),'v':scalar('input voltage volts')},'noninverting_finite_open_loop_gain','Solve exact closed-loop gain from resistive divider and finite open-loop amplification.',calc,
(('feedback fraction', 'rate', False), ('closed loop voltage gain', 'number', False), ('output voltage volts', 'number', False), ('differential input voltage volts', 'number', False), ('ideal infinite gain closed loop limit', 'number', False))),)
def infer(question,choices):return infer_models(question,choices,MODELS)
