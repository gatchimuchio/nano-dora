# SPDX-License-Identifier: Apache-2.0
"""Use momentum theory to compute ideal wake velocity, disk thrust, and power coefficient."""
from mmlu_r36q_support import *
def calc(rho,S,U,a):
    positive(rho,S,U)
    if not 0<=a<F(1,2):raise ValueError("momentum theory range")
    u=U*(1-a);v=U*(1-2*a);T=2*rho*S*U*U*a*(1-a)
    return u,v,T,T*u,4*a*(1-a)**2
MODELS=(model('ideal one dimensional wind turbine actuator disk with axial induction less than one half',{'rho':scalar('fluid density kilograms per cubic meter'),'S':scalar('disk area square meters'),'U':scalar('far upstream wind speed meters per second'),'a':rate('axial induction factor')},'actuator_disk_axial_induction','Use momentum theory to compute ideal wake velocity, disk thrust, and power coefficient.',calc,
(('disk flow velocity meters per second', 'number', False), ('far wake flow velocity meters per second', 'number', False), ('disk thrust newtons', 'number', False), ('extracted power watts', 'number', False), ('power coefficient', 'rate', False))),)
def infer(question,choices):return infer_models(question,choices,MODELS)
