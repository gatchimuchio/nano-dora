# SPDX-License-Identifier: Apache-2.0
"""Linear and quadratic weighted Cohen kappa from explicit ordered categorical table."""
from mmlu_r33q_support import *
def calc(m):
    square(m);k=len(m);m=tuple(ints(r,0,10**7) for r in m)
    if k<2:raise ValueError("ordered categories")
    rs=tuple(map(sum,m));cs=tuple(map(sum,zip(*m)));n=sum(rs);positive(n)
    def weighted(power):
        obs=sum(F(abs(i-j)**power*m[i][j],(k-1)**power*n) for i in range(k) for j in range(k))
        exp=sum(F(abs(i-j)**power*rs[i]*cs[j],(k-1)**power*n*n) for i in range(k) for j in range(k))
        positive(exp);return obs,exp,1-obs/exp
    o,e,q=weighted(2);_,_,l=weighted(1)
    return F(sum(m[i][i] for i in range(k)),n),o,e,q,l
MODELS=(model('two rater ordered category contingency table for linear and quadratic weighted cohen kappa',{"m":mat("agreement count matrix")},'ordinal_weighted_kappa','Linear and quadratic weighted Cohen kappa from explicit ordered categorical table.',calc,
(('unweighted observed agreement proportion', 'number', False), ('observed quadratic weighted disagreement', 'number', False), ('chance expected quadratic weighted disagreement', 'number', False), ('quadratic weighted kappa', 'number', False), ('linear weighted kappa', 'number', False))),)
def infer(question,choices):return infer_models(question,choices,MODELS)
