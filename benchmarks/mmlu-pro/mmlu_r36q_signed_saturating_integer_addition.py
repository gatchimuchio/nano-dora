# SPDX-License-Identifier: Apache-2.0
"""Convert integer sum to exact saturating and modulo wrapped results and indicate overflow."""
from mmlu_r36q_support import *
def calc(a,b,n):
    n=integer(n,2,30);h=2**(n-1);a=integer(a,-h,h-1);b=integer(b,-h,h-1);s=a+b
    return s,max(-h,min(h-1,s)),(s+h)%(2*h)-h,int(not -h<=s<h)
MODELS=(model('signed twos complement fixed word width saturating addition compared with wrapping arithmetic',{'a':scalar('first signed operand'),'b':scalar('second signed operand'),'n':scalar('word bit width')},'signed_saturating_integer_addition','Convert integer sum to exact saturating and modulo wrapped results and indicate overflow.',calc,
(('unbounded arithmetic sum', 'number', False), ('saturated signed sum', 'number', False), ('wrapped signed sum', 'number', False), ('overflow indicator', 'number', False))),)
def infer(question,choices):return infer_models(question,choices,MODELS)
