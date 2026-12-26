# SPDX-License-Identifier: Apache-2.0
"""Resolve tensor components from three directional strains, compute invariants and principal strains."""
from mmlu_r34q_support import *
def calc(a,b,c):
    g=2*b-a-c;avg=(a+c)/2;r=sqrt(((a-c)/2)**2+(g/2)**2)
    return g,avg,avg+r,avg-r,2*r
MODELS=(model('planar small strain rectangular rosette measured at zero forty five and ninety degrees',{'a':scalar('zero degree strain'),'b':scalar('forty five degree strain'),'c':scalar('ninety degree strain')},'rectangular_strain_rosette','Resolve tensor components from three directional strains, compute invariants and principal strains.',calc,
(('engineering shear strain', 'number', False), ('average normal strain', 'number', False), ('maximum principal strain', 'number', True), ('minimum principal strain', 'number', True), ('maximum in plane engineering shear strain', 'number', True))),)
def infer(question,choices):return infer_models(question,choices,MODELS)
