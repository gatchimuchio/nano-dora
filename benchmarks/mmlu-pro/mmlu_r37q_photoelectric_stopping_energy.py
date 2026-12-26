# SPDX-License-Identifier: Apache-2.0
"""Compute photon energy and threshold, only emit when photon energy strictly exceeds work function."""
from mmlu_r37q_support import *
def calc(h,f,w,q):
    positive(h,f,w,q);E=h*f;positive(E-w)
    return E,w/h,E-w,(E-w)/q
MODELS=(model('single photon photoelectric emission with stipulated planck constant and elementary charge',{'h':scalar('planck constant in consistent units'),'f':scalar('incident photon frequency'),'w':scalar('metal work function energy'),'q':scalar('positive elementary charge magnitude')},'photoelectric_stopping_energy','Compute photon energy and threshold, only emit when photon energy strictly exceeds work function.',calc,(('incident photon energy', 'number', False), ('threshold frequency', 'number', False), ('maximum electron kinetic energy', 'number', False), ('stopping potential magnitude', 'number', False))),)
def infer(question,choices):return infer_models(question,choices,MODELS)
