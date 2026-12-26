# SPDX-License-Identifier: Apache-2.0
"""Eliminate the assumed leading power error using two estimates at known relative spacing."""
from mmlu_r35q_support import *
def calc(a,b,r,p):
    positive(r-1);p=integer(p,1,12);s=bounded(r**p);v=(s*b-a)/(s-1)
    return v,v-b,v-a,abs(v-b),s
MODELS=(model('richardson extrapolation with leading power error from two refinement resolutions',{'a':scalar('coarse estimate'),'b':scalar('fine estimate'),'r':scalar('coarse to fine spacing ratio'),'p':scalar('known leading error order')},'richardson_two_grid','Eliminate the assumed leading power error using two estimates at known relative spacing.',calc,
(('extrapolated estimate', 'number', False), ('fine estimate signed correction', 'number', False), ('coarse estimate signed correction', 'number', False), ('fine estimated absolute error', 'number', False), ('predicted coarse to fine error factor', 'number', False))),)
def infer(question,choices):return infer_models(question,choices,MODELS)
