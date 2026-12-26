# SPDX-License-Identifier: Apache-2.0
"""Compute population mean and exact sampling mean variance using finite-population correction."""
from mmlu_r36q_support import *
def calc(x,n):
    N=len(x);n=integer(n,1,N)
    if N<2:raise ValueError("population size")
    v=sumsq(x)/N
    return mean(x),v,v*F(N-n,n*(N-1)),F(N-n,N-1)
MODELS=(model('simple random sampling without replacement from explicit finite population',{'x':vec('complete finite population values'),'n':scalar('draw count without replacement')},'finite_population_sample_mean_variance','Compute population mean and exact sampling mean variance using finite-population correction.',calc,
(('sampling mean expectation', 'number', False), ('population variance with population denominator', 'number', False), ('sampling mean variance', 'number', False), ('finite population correction factor for population variance', 'rate', False))),)
def infer(question,choices):return infer_models(question,choices,MODELS)
