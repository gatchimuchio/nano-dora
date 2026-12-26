# SPDX-License-Identifier: Apache-2.0
"""Use cumulative average per doubling scaling and difference total labor requirements for incremental production."""
from mmlu_r36q_support import *
def calc(t,r,n):
    positive(t,r)
    if r>1:raise ValueError("improvement factor")
    n=integer(n,1,30);a=t*r**n;N=2**n;total=N*a;prior=N//2*t*r**(n-1)
    return N,a,total,total-prior,(total-prior)/(N//2)
MODELS=(model('cumulative average labor time learning curve with specified per doubling improvement factor and power of two cumulative outputs',{'t':scalar('average labor hours for first unit'),'r':rate('cumulative average retention factor per doubling'),'n':scalar('count of complete production doublings')},'cumulative_average_learning_curve_doublings','Use cumulative average per doubling scaling and difference total labor requirements for incremental production.',calc,
(('cumulative produced unit count', 'number', False), ('cumulative average labor hours', 'number', False), ('total cumulative labor hours', 'number', False), ('incremental labor hours since previous doubling', 'number', False), ('incremental average labor hours per new unit', 'number', False))),)
def infer(question,choices):return infer_models(question,choices,MODELS)
