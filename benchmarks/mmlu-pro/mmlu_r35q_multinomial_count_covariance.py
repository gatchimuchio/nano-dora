# SPDX-License-Identifier: Apache-2.0
"""Counts in a multinomial have exact means, covariance and designated difference variance."""
from mmlu_r35q_support import *
def calc(n,p,q):
    n=integer(n,1);probability(p,q)
    if p+q>1:raise ValueError("distinct category probability sum")
    a=n*p*(1-p);b=n*q*(1-q);c=-n*p*q
    return n*p,n*q,a,b,c,a+b-2*c
MODELS=(model('multinomial repeated independent categorical draws with designated category pair',{'n':scalar('trial count'),'p':rate('first category probability'),'q':rate('second category probability')},'multinomial_count_covariance','Counts in a multinomial have exact means, covariance and designated difference variance.',calc,
(('first count expectation', 'number', False), ('second count expectation', 'number', False), ('first count variance', 'number', False), ('second count variance', 'number', False), ('pair covariance', 'number', False), ('variance of first minus second count', 'number', False))),)
def infer(question,choices):return infer_models(question,choices,MODELS)
