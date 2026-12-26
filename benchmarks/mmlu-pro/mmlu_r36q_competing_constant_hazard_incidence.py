# SPDX-License-Identifier: Apache-2.0
"""Integrate cause-specific hazard times survival to cumulative event risks."""
from mmlu_r36q_support import *
def calc(a,b,t):
    nonnegative(a,b,t);s=a+b;positive(s);z=math.exp(-float(s*t));d=1-z
    return z,d,a/s*d,b/s*d
MODELS=(model('hypothetical competing event risks with two constant causes and no other censoring',{'a':scalar('first cause hazard per time'),'b':scalar('second cause hazard per time'),'t':scalar('elapsed observation time')},'competing_constant_hazard_incidence','Integrate cause-specific hazard times survival to cumulative event risks.',calc,
(('event free survival probability', 'rate', True), ('cumulative all cause event probability', 'rate', True), ('first cause cumulative incidence', 'rate', True), ('second cause cumulative incidence', 'rate', True))),)
def infer(question,choices):return infer_models(question,choices,MODELS)
