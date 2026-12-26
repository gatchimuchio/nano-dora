# SPDX-License-Identifier: Apache-2.0
"""Hypothetical geometric retention, end-period margin and customer acquisition cost."""
from mmlu_r33q_support import *
def calc(m,r,d,c):
    nonnegative(m,d);positive(1-r,c);probability(r)
    v=m/(1+d-r)
    return v,v-c,v/c,1/(1-r),r/(1+d)
MODELS=(model('geometric customer retention model with guaranteed first end of period margin and independent constant retention each successive period',{"m":scalar("net contribution per active period"),"r":rate("periodic retention probability"),"d":rate("periodic discount rate"),"c":scalar("initial acquisition cost")},'retention_lifetime_value','Hypothetical geometric retention, end-period margin and customer acquisition cost.',calc,
(('present value of expected contributions before acquisition cost', 'number', False), ('net customer lifetime value after acquisition cost', 'number', False), ('contribution lifetime value to acquisition cost ratio', 'number', False), ('expected count of active contribution periods', 'number', False), ('discounted retention factor between successive contribution terms', 'number', False))),)
def infer(question,choices):return infer_models(question,choices,MODELS)
