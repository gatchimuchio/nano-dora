# SPDX-License-Identifier: Apache-2.0
"""Resolve weight, oppose known sliding direction with friction and compute net work."""
from mmlu_r37q_support import *
def calc(m,g,sn,cs,mu,x):
    positive(m,g,x);nonnegative(mu);probability(sn,cs)
    if sn*sn+cs*cs!=1 or not sn or not cs:raise ValueError("acute incline")
    N=m*g*cs;fr=mu*N;F0=m*g*sn-fr
    return N,fr,F0/m,F0*x
MODELS=(model('block sliding down a straight inclined plane with constant kinetic friction and stipulated sine cosine',{'m':scalar('positive block mass'),'g':scalar('gravitational acceleration'),'sn':scalar('inclination sine'),'cs':scalar('inclination cosine'),'mu':scalar('kinetic friction coefficient'),'x':scalar('positive downslope travel distance')},'inclined_plane_kinetic_friction','Resolve weight, oppose known sliding direction with friction and compute net work.',calc,(('normal reaction magnitude', 'number', False), ('kinetic friction force magnitude', 'number', False), ('signed downslope acceleration', 'number', False), ('net work over downslope travel', 'number', False))),)
def infer(question,choices):return infer_models(question,choices,MODELS)
