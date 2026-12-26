# SPDX-License-Identifier: Apache-2.0
"""Use parallel-axis inertia and gravitational restoring moment for small-angle angular frequency."""
from mmlu_r36q_support import *
def calc(m,I,d,g):
    positive(m,I,d,g);J=I+m*d*d;w2=m*g*d/J
    return J,w2,sqrt(w2),2*math.pi/sqrt(w2)
MODELS=(model('rigid physical pendulum with small angular displacement under uniform gravity',{'m':scalar('body mass kilograms'),'I':scalar('centroid inertia kilogram meter squared'),'d':scalar('pivot to centroid distance meters'),'g':scalar('gravitational acceleration meters per second squared')},'physical_pendulum_small_angle','Use parallel-axis inertia and gravitational restoring moment for small-angle angular frequency.',calc,
(('inertia about pivot in kilogram meter squared', 'number', False), ('angular frequency squared in reciprocal seconds squared', 'number', False), ('angular frequency in radians per second', 'number', True), ('period in seconds', 'number', True))),)
def infer(question,choices):return infer_models(question,choices,MODELS)
