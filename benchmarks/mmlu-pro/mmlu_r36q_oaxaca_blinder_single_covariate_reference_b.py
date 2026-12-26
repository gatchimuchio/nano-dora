# SPDX-License-Identifier: Apache-2.0
"""Separate mean outcome difference into composition effect and intercept plus coefficient effect under fixed reference."""
from mmlu_r36q_support import *
def calc(a,b,c,d,x,y):
    u=a+b*x;v=c+d*y;e=d*(x-y);f=(a-c)+(b-d)*x
    return u,v,u-v,e,f
MODELS=(model('two fitted linear outcome models with one covariate and group b coefficient reference oaxaca blinder decomposition',{'a':scalar('group a fitted intercept'),'b':scalar('group a fitted slope'),'c':scalar('group b fitted intercept'),'d':scalar('group b fitted slope'),'x':scalar('group a mean covariate'),'y':scalar('group b mean covariate')},'oaxaca_blinder_single_covariate_reference_b','Separate mean outcome difference into composition effect and intercept plus coefficient effect under fixed reference.',calc,
(('group a fitted mean outcome', 'number', False), ('group b fitted mean outcome', 'number', False), ('raw fitted mean outcome difference a minus b', 'number', False), ('composition component under b coefficient reference', 'number', False), ('coefficient component under b coefficient reference', 'number', False))),)
def infer(question,choices):return infer_models(question,choices,MODELS)
