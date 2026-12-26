# SPDX-License-Identifier: Apache-2.0
"""Transformed fraction from Avrami law, inverse characteristic times and instantaneous fraction rate."""
from mmlu_r34q_support import *
def calc(k,n,t):
    positive(k,t)
    if not 1<=n<=6:raise ValueError("bounded positive exponent")
    K,N,T=map(float,(k,n,t));a=K*T**N;u=math.exp(-a);f=1-u
    return f,u,(math.log(2)/K)**(1/N),K*N*T**(N-1)*u,(1/K)**(1/N)
MODELS=(model('ideal johnson mehl avrami kolmogorov isothermal phase transformation with explicit power law exponent',{'k':scalar('positive avrami rate factor'),'n':scalar('avrami exponent'),'t':scalar('elapsed transformation time')},'avrami_transformation','Transformed fraction from Avrami law, inverse characteristic times and instantaneous fraction rate.',calc,
(('transformed fraction', 'rate', True), ('untransformed fraction', 'rate', True), ('half transformation time', 'number', True), ('instantaneous transformed fraction rate', 'number', True), ('time for dimensionless avrami exponent argument of one', 'number', True))),)
def infer(question,choices):return infer_models(question,choices,MODELS)
