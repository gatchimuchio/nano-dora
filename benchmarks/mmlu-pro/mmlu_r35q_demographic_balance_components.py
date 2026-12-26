# SPDX-License-Identifier: Apache-2.0
"""Population balance partitions natural increase and net migration and standardizes by initial population."""
from mmlu_r35q_support import *
def calc(N,B,D,I,O):
    N=integer(N,1,100000000);B,D,I,O=[integer(z,0,100000000) for z in (B,D,I,O)];a=B-D;b=I-O;T=N+a+b
    if T<0:raise ValueError("nonnegative terminal population")
    return T,a,b,F(a+b,N),F(a,N),F(b,N)
MODELS=(model('abstract region population accounting with births deaths and inward outward migrations within same period',{'N':scalar('initial resident population'),'B':scalar('births count'),'D':scalar('deaths count'),'I':scalar('inward migrants count'),'O':scalar('outward migrants count')},'demographic_balance_components','Population balance partitions natural increase and net migration and standardizes by initial population.',calc,
(('terminal resident population', 'number', False), ('natural population change count', 'number', False), ('net migration count', 'number', False), ('total change relative to initial population', 'number', False), ('natural change relative to initial population', 'number', False), ('migration contribution relative to initial population', 'number', False))),)
def infer(question,choices):return infer_models(question,choices,MODELS)
