# SPDX-License-Identifier: Apache-2.0
"""Compute median, raw MAD, mean absolute deviation around median and median-centered absolute residuals."""
from mmlu_r35q_support import *
def calc(x):
    if len(x)<3:raise ValueError("sample size")
    def median(y):
        s=sorted(y);n=len(s);return (s[(n-1)//2]+s[n//2])/2
    m=median(x);d=tuple(abs(v-m) for v in x)
    return m,median(d),mean(d),d,max(d)
MODELS=(model('univariate finite sample with median based robust absolute dispersion',{'x':vec('sample data vector')},'median_absolute_deviation','Compute median, raw MAD, mean absolute deviation around median and median-centered absolute residuals.',calc,
(('sample median', 'number', False), ('raw median absolute deviation', 'number', False), ('mean absolute deviation about median', 'number', False), ('ordered absolute deviations from median', 'vector', False), ('maximum absolute deviation', 'number', False))),)
def infer(question,choices):return infer_models(question,choices,MODELS)
