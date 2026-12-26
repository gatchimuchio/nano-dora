# SPDX-License-Identifier: Apache-2.0
"""Exact discriminant, real part and squared imaginary part for conjugate roots."""
from mmlu_r35q_support import *
def calc(b,c):
    d=b*b-4*c
    if d>=0:raise ValueError("strictly negative discriminant")
    return d,-b/2,-d/4,sqrt(c),c
MODELS=(model('real monic quadratic with strictly negative discriminant and complex conjugate roots',{'b':scalar('linear coefficient'),'c':scalar('constant coefficient')},'complex_quadratic_discriminant','Exact discriminant, real part and squared imaginary part for conjugate roots.',calc,
(('discriminant', 'number', False), ('common root real part', 'number', False), ('squared root imaginary part', 'number', False), ('root modulus', 'number', True), ('squared root modulus', 'number', False))),)
def infer(question,choices):return infer_models(question,choices,MODELS)
