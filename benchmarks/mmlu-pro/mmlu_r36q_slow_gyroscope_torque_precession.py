# SPDX-License-Identifier: Apache-2.0
"""Compute spin angular momentum and slow-precession angular speed with explicit perpendicular torque."""
from mmlu_r36q_support import *
def calc(I,w,T):
    positive(I,w);nonnegative(T);L=I*w
    return L,T/L,I*w*w/2
MODELS=(model('steady slow gyroscope precession with rotor spinning and torque perpendicular to angular momentum',{'I':scalar('spin moment of inertia kilogram meter squared'),'w':scalar('spin angular speed radians per second'),'T':scalar('perpendicular external torque newton meters')},'slow_gyroscope_torque_precession','Compute spin angular momentum and slow-precession angular speed with explicit perpendicular torque.',calc,
(('spin angular momentum', 'number', False), ('steady precession angular speed radians per second', 'number', False), ('rotor spin kinetic energy joules', 'number', False))),)
def infer(question,choices):return infer_models(question,choices,MODELS)
