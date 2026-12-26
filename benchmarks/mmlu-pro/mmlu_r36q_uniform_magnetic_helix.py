# SPDX-License-Identifier: Apache-2.0
"""Compute Lorentz cyclotron frequency, radius, period, pitch and sign of charge."""
from mmlu_r36q_support import *
def calc(m,q,B,v,u):
    positive(m,B,v)
    if not q:raise ValueError("nonzero charge")
    w=abs(q)*B/m;T=2*math.pi/w
    return w,v/w,T,u*T,m*(v*v+u*u)/2
MODELS=(model('nonrelativistic charged particle in uniform magnetic field with nonzero perpendicular speed and no electric field',{'m':scalar('particle mass in consistent units'),'q':scalar('signed particle charge'),'B':scalar('magnetic field magnitude'),'v':scalar('speed perpendicular to field'),'u':scalar('signed parallel velocity')},'uniform_magnetic_helix','Compute Lorentz cyclotron frequency, radius, period, pitch and sign of charge.',calc,
(('cyclotron angular frequency magnitude', 'number', False), ('gyroradius', 'number', False), ('cyclotron period', 'number', True), ('signed helical pitch', 'number', True), ('particle kinetic energy', 'number', False))),)
def infer(question,choices):return infer_models(question,choices,MODELS)
