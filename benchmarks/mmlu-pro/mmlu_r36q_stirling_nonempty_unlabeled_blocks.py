# SPDX-License-Identifier: Apache-2.0
"""Stirling number of the second kind through exact recurrence and corresponding labeled surjections."""
from mmlu_r36q_support import *
def calc(n,k):
    n=integer(n,1,100);k=integer(k,1,n);v=[1]+[0]*n
    for i in range(1,n+1):v=[0]+[j*v[j]+v[j-1] for j in range(1,n+1)]
    return v[k],v[k]*math.factorial(k),sum(v)
MODELS=(model('set partition of labeled elements into nonempty unlabeled blocks',{'n':scalar('labeled element count'),'k':scalar('nonempty block count')},'stirling_nonempty_unlabeled_blocks','Stirling number of the second kind through exact recurrence and corresponding labeled surjections.',calc,
(('unlabeled partition count', 'number', False), ('surjective labeled function count', 'number', False), ('bell number', 'number', False))),)
def infer(question,choices):return infer_models(question,choices,MODELS)
