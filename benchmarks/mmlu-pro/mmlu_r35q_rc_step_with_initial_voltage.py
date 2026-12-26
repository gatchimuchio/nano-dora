# SPDX-License-Identifier: Apache-2.0
"""Exact exponential response with initial voltage and signed resistor current."""
from mmlu_r35q_support import *
def calc(R,C,U,V,t):
    positive(R,C);nonnegative(t);tau=R*C;decay=math.exp(-float(t/tau));vd=float(U-V)*decay;vc=float(U)-vd
    return tau,vc,vd/float(R),float(C)*vc,float(C)*vc*vc/2
MODELS=(model('ideal series resistor capacitor circuit with constant supply step and initial capacitor voltage',{'R':scalar('resistance ohms'),'C':scalar('capacitance farads'),'U':scalar('fixed supply voltage volts'),'V':scalar('initial capacitor voltage volts'),'t':scalar('elapsed seconds')},'rc_step_with_initial_voltage','Exact exponential response with initial voltage and signed resistor current.',calc,
(('time constant seconds', 'number', False), ('capacitor voltage volts', 'number', True), ('resistor current amperes toward capacitor', 'number', True), ('capacitor charge coulombs', 'number', True), ('capacitor stored energy joules', 'number', True))),)
def infer(question,choices):return infer_models(question,choices,MODELS)
