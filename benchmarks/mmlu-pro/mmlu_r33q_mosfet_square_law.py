# SPDX-License-Identifier: Apache-2.0
"""Long-channel nMOS square-law triode small-signal quantities with defined coefficient."""
from mmlu_r33q_support import *
def calc(k,o,v):
    positive(k,o,v);positive(o-v)
    i=k*(o*v-v*v/2)
    return i,k*o*o/2,k*v,k*(o-v),i*v
MODELS=(model('ideal long channel nmos in triode region using current coefficient k with square law saturation current k times overdrive squared divided by two',{"k":scalar("conduction coefficient in milliamperes per volt squared"),"o":scalar("gate overdrive in volts"),"v":scalar("drain source voltage in volts")},'mosfet_square_law','Long-channel nMOS square-law triode small-signal quantities with defined coefficient.',calc,
(('drain current in milliamperes', 'number', False), ('saturation boundary current in milliamperes', 'number', False), ('small signal transconductance in millisiemens', 'number', False), ('small signal drain conductance in millisiemens', 'number', False), ('drain power in milliwatts', 'number', False))),)
def infer(question,choices):return infer_models(question,choices,MODELS)
