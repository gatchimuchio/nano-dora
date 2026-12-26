# SPDX-License-Identifier: Apache-2.0
"""Fourth-order central first and second derivative approximations and second-order comparison."""
from mmlu_r36q_support import *
def calc(y,h):
    positive(h)
    if len(y)!=5:raise ValueError("five samples")
    a,b,c,d,e=y
    return (a-8*b+8*d-e)/(12*h),(-a+16*b-30*c+16*d-e)/(12*h*h),(b-2*c+d)/(h*h)
MODELS=(model('five point symmetric equally spaced finite difference stencil',{'y':vec('ordered five stencil values'),'h':scalar('positive sample spacing')},'five_point_centered_stencil','Fourth-order central first and second derivative approximations and second-order comparison.',calc,
(('fourth order first derivative estimate', 'number', False), ('fourth order second derivative estimate', 'number', False), ('three point second derivative estimate', 'number', False))),)
def infer(question,choices):return infer_models(question,choices,MODELS)
