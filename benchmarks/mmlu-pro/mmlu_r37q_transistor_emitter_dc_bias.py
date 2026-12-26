# SPDX-License-Identifier: Apache-2.0
"""Use emitter voltage and resistor current, partition collector and base current."""
from mmlu_r37q_support import *
def calc(Vb,Vbe,Re,beta):
    positive(Vbe,Re,beta,Vb-Vbe);Ve=Vb-Vbe;Ie=Ve/Re;Ib=Ie/(beta+1)
    return Ve,Ie,Ib,beta*Ib
MODELS=(model('ideal active mode bipolar transistor emitter resistor circuit with fixed base voltage',{'Vb':scalar('fixed base voltage relative to ground'),'Vbe':scalar('positive base emitter voltage drop'),'Re':scalar('positive emitter resistor'),'beta':scalar('positive current gain')},'transistor_emitter_dc_bias','Use emitter voltage and resistor current, partition collector and base current.',calc,(('emitter voltage', 'number', False), ('emitter current', 'number', False), ('base current', 'number', False), ('collector current', 'number', False))),)
def infer(question,choices):return infer_models(question,choices,MODELS)
