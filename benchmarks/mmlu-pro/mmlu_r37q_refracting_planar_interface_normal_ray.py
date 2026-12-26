# SPDX-License-Identifier: Apache-2.0
"""Apply Snell law below critical condition and maintain frequency across boundary."""
from mmlu_r37q_support import *
def calc(a,b,u,l):
    positive(a,b,l);probability(u);positive(u);v=a*u/b
    if v>=1:raise ValueError("transmitted propagating ray required")
    return v,l*a/b,a/b,b/a
MODELS=(model('single plane refracting boundary with transparent positive indices and stipulated incident sine',{'a':scalar('incident medium refractive index'),'b':scalar('transmitted medium refractive index'),'u':scalar('incident angle sine'),'l':scalar('incident wavelength in incident medium')},'refracting_planar_interface_normal_ray','Apply Snell law below critical condition and maintain frequency across boundary.',calc,(('transmitted angle sine', 'number', False), ('transmitted medium wavelength', 'number', False), ('transmitted to incident phase velocity ratio', 'number', False), ('transmitted to incident index ratio', 'number', False))),)
def infer(question,choices):return infer_models(question,choices,MODELS)
