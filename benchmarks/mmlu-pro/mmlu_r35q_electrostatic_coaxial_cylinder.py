# SPDX-License-Identifier: Apache-2.0
"""Logarithmic coaxial capacitance and radial electric field follow Gauss law."""
from mmlu_r35q_support import *
def calc(a,b,e,V,L):
    positive(a,b,e,L)
    if a>=b:raise ValueError("ordered radii")
    z=math.log(float(b/a));c=2*math.pi*float(e*L)/z;q=c*float(V)
    return c,q,c*float(V*V)/2,float(V/a)/z,float(V/b)/z
MODELS=(model('ideal infinitely long coaxial cylindrical capacitor with homogeneous dielectric and supplied permittivity',{'a':scalar('inner conductor radius metres'),'b':scalar('outer conductor inner radius metres'),'e':scalar('dielectric permittivity farads per metre'),'V':scalar('inner to outer voltage volts'),'L':scalar('active capacitor length metres')},'electrostatic_coaxial_cylinder','Logarithmic coaxial capacitance and radial electric field follow Gauss law.',calc,
(('capacitance farads', 'number', True), ('inner conductor net charge coulombs', 'number', True), ('stored electrostatic energy joules', 'number', True), ('inner surface outward electric field volts per metre', 'number', True), ('outer conductor inner surface outward field volts per metre', 'number', True))),)
def infer(question,choices):return infer_models(question,choices,MODELS)
