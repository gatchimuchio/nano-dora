# SPDX-License-Identifier: Apache-2.0
"""Hertz elastic normal contact predicts contact radius from effective radius and modulus; bound contact radius small relative to both spheres."""
from mmlu_r35q_support import *
def calc(r,s,E,P):
    positive(r,s,E,P);R=r*s/(r+s);a=float(3*P*R/(4*E))**(1/3)
    if a>float(min(r,s))/10:raise ValueError("small contact assumption")
    return R,a,a*a/float(R),3*float(P)/(2*math.pi*a*a),3*float(P)/(2*a*a/float(R))
MODELS=(model('frictionless elastic spherical hertz contact with prescribed effective elastic modulus',{'r':scalar('first sphere radius metres'),'s':scalar('second sphere radius metres'),'E':scalar('effective elastic modulus pascals'),'P':scalar('normal compressive load newtons')},'elastic_sphere_hertz','Hertz elastic normal contact predicts contact radius from effective radius and modulus; bound contact radius small relative to both spheres.',calc,
(('effective curvature radius metres', 'number', False), ('contact radius metres', 'number', True), ('mutual normal approach metres', 'number', True), ('maximum contact pressure pascals', 'number', True), ('incremental normal stiffness newtons per metre', 'number', True))),)
def infer(question,choices):return infer_models(question,choices,MODELS)
