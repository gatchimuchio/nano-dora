# SPDX-License-Identifier: Apache-2.0
"""Solve linear weights that match both present value and first duration moment in a common yield environment."""
from mmlu_r36q_support import *
def calc(V,D,a,b):
    positive(V,D,a,b)
    if not a<D<b:raise ValueError("interior long-only matching")
    w=(b-D)/(b-a);x=V*w;y=V-x
    return w,1-w,x,y,a*x+b*y
MODELS=(model('hypothetical long only two asset dollar duration matching against a fixed liability present value and macaulay duration',{'V':cash('liability present value'),'D':scalar('liability duration years'),'a':scalar('first bond duration years'),'b':scalar('second bond duration years')},'two_bond_duration_matching','Solve linear weights that match both present value and first duration moment in a common yield environment.',calc,
(('first bond market value weight', 'rate', False), ('second bond market value weight', 'rate', False), ('first bond market value allocation', 'number', False), ('second bond market value allocation', 'number', False), ('total dollar duration before yield scaling', 'number', False))),)
def infer(question,choices):return infer_models(question,choices,MODELS)
