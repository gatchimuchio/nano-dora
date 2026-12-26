# SPDX-License-Identifier: Apache-2.0
"""Integrate piecewise acceleration without conflating segment starting velocities."""
from mmlu_r37q_support import *
def calc(u,a,b,t,q):
    positive(t,q);v1=u+a*t;v2=v1+b*q;x1=(u+v1)*t/2;x2=(v1+v2)*q/2
    return v1,v2,x1+x2,(x1+x2)/(t+q)
MODELS=(model('two consecutive equal direction constant acceleration time segments in one dimension',{'u':scalar('initial signed velocity'),'a':scalar('first signed acceleration'),'b':scalar('second signed acceleration'),'t':scalar('first duration'),'q':scalar('second duration')},'constant_acceleration_two_phase_motion','Integrate piecewise acceleration without conflating segment starting velocities.',calc,(('interface signed velocity', 'number', False), ('final signed velocity', 'number', False), ('total signed displacement', 'number', False), ('average signed velocity', 'number', False))),)
def infer(question,choices):return infer_models(question,choices,MODELS)
