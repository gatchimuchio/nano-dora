# SPDX-License-Identifier: Apache-2.0
"""Compute compressibility factor and pressure, isothermal pressure derivative and ideal deviation."""
from mmlu_r36q_support import *
def calc(R,T,d,B):
    positive(R,T,d);z=1+B*d;der=R*T*(1+2*B*d)
    positive(z,der)
    return z,d*R*T*z,der,d*R*T*(z-1),R*T*d
MODELS=(model('truncated second virial gas equation at fixed temperature using molar density expansion',{'R':scalar('gas constant consistent units'),'T':scalar('absolute temperature'),'d':scalar('molar density'),'B':scalar('second virial volume coefficient')},'second_virial_pressure_density','Compute compressibility factor and pressure, isothermal pressure derivative and ideal deviation.',calc,
(('truncated compressibility factor', 'number', False), ('truncated pressure', 'number', False), ('isothermal pressure derivative by molar density', 'number', False), ('nonideal pressure deviation', 'number', False), ('ideal pressure at same density', 'number', False))),)
def infer(question,choices):return infer_models(question,choices,MODELS)
