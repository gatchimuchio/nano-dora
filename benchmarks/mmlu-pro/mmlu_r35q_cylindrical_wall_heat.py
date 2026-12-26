# SPDX-License-Identifier: Apache-2.0
"""Cylindrical resistance is logarithmic; flux differs with surface circumference."""
from mmlu_r35q_support import *
def calc(r,s,L,k,T,U):
    positive(r,s,L,k,T,U)
    if r>=s:raise ValueError("ordered radii")
    R=math.log(float(s/r))/(2*math.pi*float(L*k));Q=float(T-U)/R
    return R,Q,Q/(2*math.pi*float(r*L)),Q/(2*math.pi*float(s*L)), (r/s)
MODELS=(model('steady one dimensional radial conductive heat transfer through homogeneous cylindrical wall',{'r':scalar('inner radius metres'),'s':scalar('outer radius metres'),'L':scalar('cylinder length metres'),'k':scalar('constant thermal conductivity watts per metre kelvin'),'T':scalar('inner wall temperature kelvin'),'U':scalar('outer wall temperature kelvin')},'cylindrical_wall_heat','Cylindrical resistance is logarithmic; flux differs with surface circumference.',calc,
(('radial thermal resistance kelvins per watt', 'number', True), ('outward heat flow watts', 'number', True), ('inner wall outward heat flux watts per square metre', 'number', True), ('outer wall outward heat flux watts per square metre', 'number', True), ('outer to inner heat flux ratio', 'number', False))),)
def infer(question,choices):return infer_models(question,choices,MODELS)
