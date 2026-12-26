# SPDX-License-Identifier: Apache-2.0
"""Compute lag autocovariance, autocorrelation and first difference sum with declared estimator."""
from mmlu_r36q_support import *
def calc(x,k):
    n=len(x);k=integer(k,1,n-1);u=mean(x);z=tuple(v-u for v in x);d=dot(z,z)
    positive(d);a=sum(z[i]*z[i-k] for i in range(k,n))
    return u,d/n,a/n,a/d,x[-1]-x[0]
MODELS=(model('sample time series autocorrelation with full sample mean and unadjusted lag numerator',{'x':vec('ordered time series values'),'k':scalar('positive autocorrelation lag')},'sample_autocorrelation_lag','Compute lag autocovariance, autocorrelation and first difference sum with declared estimator.',calc,
(('sample mean', 'number', False), ('lag zero autocovariance', 'number', False), ('requested lag autocovariance', 'number', False), ('requested lag autocorrelation', 'number', False), ('sum of first differences', 'number', False))),)
def infer(question,choices):return infer_models(question,choices,MODELS)
