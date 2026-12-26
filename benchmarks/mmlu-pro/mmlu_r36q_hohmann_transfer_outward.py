# SPDX-License-Identifier: Apache-2.0
"""Use vis-viva energy and two tangential impulse differences in a Kepler field."""
from mmlu_r36q_support import *
def calc(u,r,s):
    positive(u,r,s)
    if s<=r:raise ValueError("outward transfer")
    a=(r+s)/2;v=sqrt(u/r);w=sqrt(u/s);p=sqrt(u*(2/r-1/a));q=sqrt(u*(2/s-1/a))
    return a,-u/(2*a),p-v,w-q,p-v+w-q
MODELS=(model('coplanar prograde hohmann transfer between circular orbits with outer radius greater than inner and no losses',{'u':scalar('central gravitational parameter'),'r':scalar('initial circular radius'),'s':scalar('final circular radius')},'hohmann_transfer_outward','Use vis-viva energy and two tangential impulse differences in a Kepler field.',calc,
(('transfer semimajor axis', 'number', False), ('transfer specific orbital energy', 'number', False), ('first positive velocity impulse', 'number', True), ('second positive velocity impulse', 'number', True), ('total delta v', 'number', True))),)
def infer(question,choices):return infer_models(question,choices,MODELS)
