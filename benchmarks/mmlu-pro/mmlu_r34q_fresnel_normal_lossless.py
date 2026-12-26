# SPDX-License-Identifier: Apache-2.0
"""Electric field Fresnel amplitude reflection/transmission coefficients and power fractions."""
from mmlu_r34q_support import *
def calc(a,b):
    positive(a,b);r=(a-b)/(a+b);t=2*a/(a+b);R=r*r;T=b/a*t*t
    return r,t,R,T,a/b,R+T
MODELS=(model('normal incidence plane electromagnetic wave at lossless nonmagnetic dielectric interface',{'a':scalar('incident medium refractive index'),'b':scalar('transmission medium refractive index')},'fresnel_normal_lossless','Electric field Fresnel amplitude reflection/transmission coefficients and power fractions.',calc,
(('electric field reflection coefficient', 'number', False), ('electric field transmission coefficient', 'number', False), ('reflected power fraction', 'rate', False), ('transmitted power fraction', 'rate', False), ('transmitted to incident wavelength ratio', 'number', False), ('sum of reflected and transmitted power fractions', 'rate', False))),)
def infer(question,choices):return infer_models(question,choices,MODELS)
