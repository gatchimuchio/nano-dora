# SPDX-License-Identifier: Apache-2.0
"""Mass flow and normal momentum change determine ideal force and incoming kinetic power."""
from mmlu_r35q_support import *
def calc(A,v,rho,t):
    positive(A,v,rho,t);Q=A*v;m=rho*Q;F0=m*v
    return Q,m,F0,m*v*v/2,F0*t
MODELS=(model('incompressible flat stationary plate with normal incoming free jet and zero outlet normal velocity',{'A':scalar('jet cross section square metres'),'v':scalar('jet velocity metres per second'),'rho':scalar('fluid density kilograms per cubic metre'),'t':scalar('exposure seconds')},'elastic_jet_normal_plate','Mass flow and normal momentum change determine ideal force and incoming kinetic power.',calc,
(('volume flow cubic metres per second', 'number', False), ('mass flow kilograms per second', 'number', False), ('normal force on plate newtons', 'number', False), ('incoming kinetic power watts', 'number', False), ('impulse on stationary plate newton seconds', 'number', False))),)
def infer(question,choices):return infer_models(question,choices,MODELS)
