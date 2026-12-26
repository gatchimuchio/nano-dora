# SPDX-License-Identifier: Apache-2.0
"""Lumped energy balance gives exponential temperature decay and released energy."""
from mmlu_r34q_support import *
def calc(a,x,C,G,t):
    positive(C,G);nonnegative(t)
    if x<a:raise ValueError("cooling model")
    tau=C/G;f=math.exp(-float(t/tau));y=a+(x-a)*f
    return tau,y,C*(x-y),G*(y-a),G*(x-a),f
MODELS=(model('ideal lumped isothermal body cooling into fixed temperature environment with constant conductance',{'a':scalar('fixed ambient temperature'),'x':scalar('initial body temperature'),'C':scalar('constant heat capacity'),'G':scalar('constant thermal conductance'),'t':scalar('elapsed time')},'lumped_transient_thermal','Lumped energy balance gives exponential temperature decay and released energy.',calc,
(('thermal time constant', 'number', False), ('body temperature at elapsed time', 'number', True), ('released thermal energy at elapsed time', 'number', True), ('thermal loss rate at elapsed time', 'number', True), ('initial thermal loss rate', 'number', False), ('remaining excess temperature fraction', 'rate', True))),)
def infer(question,choices):return infer_models(question,choices,MODELS)
