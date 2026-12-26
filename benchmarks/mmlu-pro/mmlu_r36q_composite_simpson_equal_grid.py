# SPDX-License-Identifier: Apache-2.0
"""Integrate uniform samples by the composite one-third rule and compare trapezoidal quadrature."""
from mmlu_r36q_support import *
def calc(y,h):
    positive(h);n=len(y)-1
    if n<2 or n%2:raise ValueError("positive even number of subintervals")
    a=h*(y[0]+y[-1]+4*sum(y[1:-1:2])+2*sum(y[2:-1:2]))/3
    b=h*((y[0]+y[-1])/2+sum(y[1:-1]))
    return a,b,b-a,n*h
MODELS=(model('composite simpson one third quadrature on an equally spaced closed grid',{'y':vec('ordered grid function values'),'h':scalar('positive grid spacing')},'composite_simpson_equal_grid','Integrate uniform samples by the composite one-third rule and compare trapezoidal quadrature.',calc,
(('simpson quadrature estimate', 'number', False), ('trapezoidal quadrature estimate', 'number', False), ('trapezoidal minus simpson estimate', 'number', False), ('integration interval length', 'number', False))),)
def infer(question,choices):return infer_models(question,choices,MODELS)
