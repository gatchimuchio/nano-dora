# SPDX-License-Identifier: Apache-2.0
"""Elastic torsion of serial shaft segments under common applied torque."""
from mmlu_r33q_support import *
def calc(t,l,g,j):
    matching(l,g,j);positive(t,*l,*g,*j)
    c=tuple(x/(y*z) for x,y,z in zip(l,g,j));angles=tuple(t*x for x in c);s=sum(c)
    return angles,sum(angles),1/s,t*t*s/2,s
MODELS=(model('linearly elastic stepped circular shaft in series under common positive torque',{"t":scalar("torque in newton meters"),"l":vec("segment lengths"),"g":vec("segment shear moduli"),"j":vec("segment polar second moments")},'stepped_torsion_shaft','Elastic torsion of serial shaft segments under common applied torque.',calc,
(('segment twist angles in radians', 'vector', False), ('total angle of twist in radians', 'number', False), ('equivalent torsion stiffness', 'number', False), ('elastic strain energy in joules', 'number', False), ('equivalent torsion compliance', 'number', False))),)
def infer(question,choices):return infer_models(question,choices,MODELS)
