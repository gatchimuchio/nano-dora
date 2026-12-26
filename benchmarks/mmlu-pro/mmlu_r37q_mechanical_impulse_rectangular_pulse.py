# SPDX-License-Identifier: Apache-2.0
"""Integrate constant acceleration for displacement, velocity and work energy change."""
from mmlu_r37q_support import *
def calc(m,u,f,t):
    positive(m,t);j=f*t;v=u+j/m;d=(u+v)*t/2
    return j,v,d,m*(v*v-u*u)/2
MODELS=(model('constant net force impulse on a freely translating point mass in one dimension',{'m':scalar('positive mass'),'u':scalar('initial signed velocity'),'f':scalar('constant signed force'),'t':scalar('positive pulse duration')},'mechanical_impulse_rectangular_pulse','Integrate constant acceleration for displacement, velocity and work energy change.',calc,(('signed impulse', 'number', False), ('final signed velocity', 'number', False), ('signed displacement during pulse', 'number', False), ('kinetic energy change', 'number', False))),)
def infer(question,choices):return infer_models(question,choices,MODELS)
