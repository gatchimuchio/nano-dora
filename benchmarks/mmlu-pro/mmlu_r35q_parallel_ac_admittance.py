# SPDX-License-Identifier: Apache-2.0
"""Reactive branch currents oppose and signed reactive power is determined by net inductive current."""
from mmlu_r35q_support import *
def calc(V,R,L,C):
    positive(V,R,L,C);i=V/R;q=V/L-V/C;P=V*i;Q=V*q
    return i,q,P,Q,i*i+q*q
MODELS=(model('single phase ideal sinusoidal source feeding parallel resistive inductive capacitive branches',{'V':scalar('source rms voltage volts'),'R':scalar('resistive branch impedance ohms'),'L':scalar('inductive reactance magnitude ohms'),'C':scalar('capacitive reactance magnitude ohms')},'parallel_ac_admittance','Reactive branch currents oppose and signed reactive power is determined by net inductive current.',calc,
(('in phase branch current amperes', 'number', False), ('net lagging reactive current amperes', 'number', False), ('real power watts', 'number', False), ('net inductive reactive power var', 'number', False), ('total rms current squared', 'number', False))),)
def infer(question,choices):return infer_models(question,choices,MODELS)
