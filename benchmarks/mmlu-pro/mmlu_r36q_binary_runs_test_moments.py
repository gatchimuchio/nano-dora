# SPDX-License-Identifier: Apache-2.0
"""Count observed runs and use conditional Wald-Wolfowitz null moments."""
from mmlu_r36q_support import *
def calc(x):
    x=ints(x,0,1);n=len(x);a=sum(x);b=n-a
    if n<2 or not a or not b:raise ValueError("both symbols")
    k=1+sum(u!=v for u,v in zip(x,x[1:]))
    return k,1+F(2*a*b,n),F(2*a*b*(2*a*b-n),n*n*(n-1)),(a,b)
MODELS=(model('binary sequence with both symbols present runs statistic under random ordering',{'x':vec('ordered binary sequence')},'binary_runs_test_moments','Count observed runs and use conditional Wald-Wolfowitz null moments.',calc,
(('observed run count', 'number', False), ('null expected run count', 'number', False), ('null run count variance', 'number', False), ('binary class counts one then zero', 'vector', False))),)
def infer(question,choices):return infer_models(question,choices,MODELS)
