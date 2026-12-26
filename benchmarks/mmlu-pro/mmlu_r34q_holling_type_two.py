# SPDX-License-Identifier: Apache-2.0
"""Search and handling time accounting yields prey consumption saturation and half-saturation density."""
from mmlu_r34q_support import *
def calc(a,h,n):
    positive(a,h);nonnegative(n);d=1+a*h*n;r=a*n/d
    return r,1/h,r*h,1-r*h,1/(a*h),a/d**2
MODELS=(model('ideal ecological holling type two saturating functional response with positive handling time',{'a':scalar('encounter coefficient'),'h':scalar('handling time per item'),'n':scalar('abstract prey density')},'holling_type_two','Search and handling time accounting yields prey consumption saturation and half-saturation density.',calc,
(('individual consumption rate', 'number', False), ('asymptotic maximum individual consumption rate', 'number', False), ('handling time fraction', 'rate', False), ('search time fraction', 'rate', False), ('half saturation prey density', 'number', False), ('local consumption rate density derivative', 'number', False))),)
def infer(question,choices):return infer_models(question,choices,MODELS)
