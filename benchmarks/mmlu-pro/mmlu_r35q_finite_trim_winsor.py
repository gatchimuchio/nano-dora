# SPDX-License-Identifier: Apache-2.0
"""Remove symmetric order-statistic tails or replace them by nearest retained values."""
from mmlu_r35q_support import *
def calc(x,k):
    n=len(x);k=integer(k,0,n//2)
    if n-2*k<2:raise ValueError("at least two retained observations")
    s=sorted(x);t=s[k:n-k];w=[t[0]]*k+t+[t[-1]]*k
    return mean(t),mean(w),samplevar(w),t[-1]-t[0],n-2*k
MODELS=(model('symmetric integer trimmed and winsorized sample summaries',{'x':vec('sample vector'),'k':scalar('observations per tail')},'finite_trim_winsor','Remove symmetric order-statistic tails or replace them by nearest retained values.',calc,
(('trimmed mean', 'number', False), ('winsorized mean', 'number', False), ('winsorized sample variance', 'number', False), ('trimmed range', 'number', False), ('trimmed sample size', 'number', False))),)
def infer(question,choices):return infer_models(question,choices,MODELS)
