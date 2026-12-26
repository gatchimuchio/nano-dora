# SPDX-License-Identifier: Apache-2.0
"""Calculate standard error of change and signed reliable change index under specified measurement assumptions."""
from mmlu_r36q_support import *
def calc(s,r,x,y):
    positive(s);probability(r)
    if r==1:raise ValueError("nonzero error")
    v=s*s*(1-r);d=y-x;z=sqrt(2*v)
    return v,sqrt(v),z,d/z,d
MODELS=(model('hypothetical repeated score reliable change calculation with equal independent measurement errors and pretest reliability',{'s':scalar('common observed score standard deviation'),'r':rate('common classical score reliability'),'x':scalar('earlier observed score'),'y':scalar('later observed score')},'reliable_change_standard_error','Calculate standard error of change and signed reliable change index under specified measurement assumptions.',calc,
(('single score measurement error variance', 'number', False), ('single score standard error of measurement', 'number', True), ('standard error of change score', 'number', False), ('signed reliable change index', 'number', False), ('observed score change', 'number', False))),)
def infer(question,choices):return infer_models(question,choices,MODELS)
