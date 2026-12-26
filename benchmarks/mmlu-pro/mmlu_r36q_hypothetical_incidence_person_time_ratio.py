# SPDX-License-Identifier: Apache-2.0
"""Compute crude incidence rates, rate ratio and exact conditional null expected allocation."""
from mmlu_r36q_support import *
def calc(a,b,x,y):
    a=integer(a,0);b=integer(b,1);positive(x,y);u=a/x;v=b/y
    return u,v,u-v,u/v,(a+b)*x/(x+y)
MODELS=(model('hypothetical two cohort event count and person time comparison with independent constant poisson event rates',{'a':scalar('first cohort event count'),'b':scalar('second cohort event count'),'x':scalar('first cohort accumulated person time'),'y':scalar('second cohort accumulated person time')},'hypothetical_incidence_person_time_ratio','Compute crude incidence rates, rate ratio and exact conditional null expected allocation.',calc,
(('first cohort incidence rate', 'number', False), ('second cohort incidence rate', 'number', False), ('incidence rate difference', 'number', False), ('incidence rate ratio', 'number', False), ('expected first event count under equal rate null conditional on total events', 'number', False))),)
def infer(question,choices):return infer_models(question,choices,MODELS)
