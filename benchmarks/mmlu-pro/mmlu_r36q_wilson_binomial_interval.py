# SPDX-License-Identifier: Apache-2.0
"""Compute Wilson center and half width accounting for finite sample uncertainty."""
from mmlu_r36q_support import *
def calc(k,n,z):
    n=integer(n,1,1000000);k=integer(k,0,n);positive(z);p=F(k,n);u=z*z/n;d=1+u
    c=(p+u/2)/d;h=z*sqrt((p*(1-p)+u/4)/n)/d
    return p,c,h,c-h,c+h
MODELS=(model('binomial proportion wilson score interval with supplied positive normal critical value',{'k':scalar('success count'),'n':scalar('trial count'),'z':scalar('positive critical normal quantile')},'wilson_binomial_interval','Compute Wilson center and half width accounting for finite sample uncertainty.',calc,
(('raw success proportion', 'rate', False), ('wilson center', 'rate', False), ('wilson half width', 'number', True), ('wilson lower confidence limit', 'rate', True), ('wilson upper confidence limit', 'rate', True))),)
def infer(question,choices):return infer_models(question,choices,MODELS)
