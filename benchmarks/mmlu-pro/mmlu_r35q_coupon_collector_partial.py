# SPDX-License-Identifier: Apache-2.0
"""Sum of independent geometric waiting periods for partial uniform coupon collection."""
from mmlu_r35q_support import *
def calc(n,k,j):
    n=integer(n,2,1000);k=integer(k,1,n);j=integer(j,0,k-1)
    p=[F(n-i,n) for i in range(j,k)]
    return sum(1/x for x in p),sum((1-x)/x**2 for x in p),p[0],p[-1],F(k-j)
MODELS=(model('uniform independent coupon draws until a specified number of distinct categories collected',{'n':scalar('total category count'),'k':scalar('desired distinct category count'),'j':scalar('already collected category count')},'coupon_collector_partial','Sum of independent geometric waiting periods for partial uniform coupon collection.',calc,
(('expected additional draws', 'number', False), ('variance of additional draws', 'number', False), ('next draw new category probability', 'rate', False), ('last stage new category probability', 'rate', False), ('number of additional distinct categories required', 'number', False))),)
def infer(question,choices):return infer_models(question,choices,MODELS)
