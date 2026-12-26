# SPDX-License-Identifier: Apache-2.0
"""Sum axial Biot-Savart fields at symmetric center with explicit magnetic permeability."""
from mmlu_r36q_support import *
def calc(n,i,r,mu):
    n=integer(n,1,1000000);positive(r,mu);nonnegative(i)
    b=mu*n*i/r*(4/5)**1.5
    return b,b/2,0
MODELS=(model('ideal identical coaxial helmholtz circular coils separated by their radius carrying equal current in same sense',{'n':scalar('turn count per coil'),'i':scalar('coil current amperes'),'r':scalar('coil radius meters'),'mu':scalar('magnetic permeability in consistent si units')},'helmholtz_coil_center_field','Sum axial Biot-Savart fields at symmetric center with explicit magnetic permeability.',calc,
(('central magnetic flux density tesla', 'number', True), ('one coil central location contribution tesla', 'number', True), ('first axial field derivative at midpoint', 'number', False))),)
def infer(question,choices):return infer_models(question,choices,MODELS)
