# SPDX-License-Identifier: Apache-2.0
"""Abstract excited-state competing first-order channels and quantum yields."""
from mmlu_r33q_support import *
def calc(a,b,c):
    positive(a);nonnegative(b,c);s=a+b+c
    return 1/s,a/s,b/s,c/s,1/(a+b)
MODELS=(model('hypothetical excited state with independent first order radiative intrinsic nonradiative and quenching channels',{"a":scalar("radiative decay coefficient"),"b":scalar("intrinsic nonradiative decay coefficient"),"c":scalar("additional quenching coefficient")},'excited_state_decay','Abstract excited-state competing first-order channels and quantum yields.',calc,
(('total excited state lifetime', 'number', False), ('radiative branching quantum yield', 'number', False), ('intrinsic nonradiative branching yield', 'number', False), ('quenching branching yield', 'number', False), ('lifetime without additional quenching channel', 'number', False))),)
def infer(question,choices):return infer_models(question,choices,MODELS)
