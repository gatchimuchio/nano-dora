# SPDX-License-Identifier: Apache-2.0
"""Use cancellation of transverse forces and subsequent magnetic-only circular motion."""
from mmlu_r37q_support import *
def calc(E,B,q,m):
    positive(E,B,m,abs(q));v0=E/B;rc=m*v0/(abs(q)*B)
    return v0,abs(q)*E,rc,m*v0*v0/2
MODELS=(model('nonrelativistic velocity selector with uniform transverse perpendicular electric and magnetic fields',{'E':scalar('electric field magnitude'),'B':scalar('magnetic flux density magnitude'),'q':scalar('nonzero signed particle charge'),'m':scalar('positive particle mass')},'charged_particle_crossed_field_selector','Use cancellation of transverse forces and subsequent magnetic-only circular motion.',calc,(('selected scalar speed', 'number', False), ('electric force magnitude', 'number', False), ('magnetic only curvature radius', 'number', False), ('selected kinetic energy', 'number', False))),)
def infer(question,choices):return infer_models(question,choices,MODELS)
