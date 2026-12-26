# SPDX-License-Identifier: Apache-2.0
"""Solve first-order RL response and instantaneous resistor/inductor powers at specified time."""
from mmlu_r36q_support import *
def calc(R,L,V,i,t):
    positive(R,L);nonnegative(t);tau=L/R;z=V/R+(i-V/R)*math.exp(-float(t/tau));u=V-R*z
    return tau,V/R,z,u,u/L
MODELS=(model('series rl circuit with constant applied voltage and given initial inductor current at switch instant',{'R':scalar('resistance ohms'),'L':scalar('inductance henries'),'V':scalar('applied dc voltage volts'),'i':scalar('initial inductor current amperes'),'t':scalar('elapsed seconds')},'series_rl_dc_switch_step','Solve first-order RL response and instantaneous resistor/inductor powers at specified time.',calc,
(('time constant seconds', 'number', False), ('steady current amperes', 'number', False), ('instantaneous current amperes', 'number', True), ('inductor voltage volts', 'number', True), ('current time derivative amperes per second', 'number', True))),)
def infer(question,choices):return infer_models(question,choices,MODELS)
