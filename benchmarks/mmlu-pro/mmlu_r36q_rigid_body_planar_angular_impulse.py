# SPDX-License-Identifier: Apache-2.0
"""Apply angular impulse momentum law and compute change in kinetic energy."""
from mmlu_r36q_support import *
def calc(I,w,J):
    positive(I);z=w+J/I
    return I*w,I*z,z,I*z*z/2,I*(z*z-w*w)/2
MODELS=(model('rigid planar body about fixed frictionless axis receiving a finite signed angular impulse',{'I':scalar('moment of inertia kilogram meter squared'),'w':scalar('initial signed angular speed radians per second'),'J':scalar('signed applied angular impulse newton meter seconds')},'rigid_body_planar_angular_impulse','Apply angular impulse momentum law and compute change in kinetic energy.',calc,
(('initial angular momentum', 'number', False), ('final angular momentum', 'number', False), ('final angular speed radians per second', 'number', False), ('final rotational kinetic energy joules', 'number', False), ('change in rotational kinetic energy joules', 'number', False))),)
def infer(question,choices):return infer_models(question,choices,MODELS)
