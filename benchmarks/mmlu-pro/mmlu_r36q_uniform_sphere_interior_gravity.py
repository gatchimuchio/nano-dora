# SPDX-License-Identifier: Apache-2.0
"""Use interior enclosed mass and continuous Newtonian potential."""
from mmlu_r36q_support import *
def calc(M,R,r,G):
    positive(M,R,G);nonnegative(r)
    if r>R:raise ValueError("interior")
    m=M*(r/R)**3
    return m,G*M*r/R**3,-G*M*(3-(r/R)**2)/(2*R),-G*M/R
MODELS=(model('uniform density gravitating sphere evaluated at interior radial position with zero potential at infinity',{'M':scalar('total sphere mass'),'R':scalar('sphere outer radius'),'r':scalar('interior observation radius'),'G':scalar('gravitational constant in consistent units')},'uniform_sphere_interior_gravity','Use interior enclosed mass and continuous Newtonian potential.',calc,
(('interior enclosed mass', 'number', False), ('inward gravitational acceleration magnitude', 'number', False), ('interior gravitational potential', 'number', False), ('surface gravitational potential', 'number', False))),)
def infer(question,choices):return infer_models(question,choices,MODELS)
