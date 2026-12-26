# SPDX-License-Identifier: Apache-2.0
"""Pearson contingency statistic and dimension-adjusted Cramer's V."""
from mmlu_r31q_support import *
def parts(a):
    r=len(a);c=len(a[0])
    if r<2 or c<2:raise ValueError("contingency dimensions")
    for row in a:
        for x in row:integer(x,0,1000000)
    rs=[sum(row) for row in a];cs=[sum(col) for col in zip(*a)];n=sum(rs);positive(*rs,*cs)
    expected=[[rs[i]*cs[j]/n for j in range(c)] for i in range(r)]
    chi=sum((a[i][j]-expected[i][j])**2/expected[i][j] for i in range(r) for j in range(c))
    return chi,(r-1)*(c-1),sqrt(chi/(n*min(r-1,c-1))),expected
MODELS=(Model(r"pearson contingency table analysis of observed counts without continuity correction",{"a":mat("observed count matrix")},{
r"pearson chi squared statistic":out("contingency_pearson","Sum squared observed-minus-expected differences divided by expected counts.",lambda a:parts(a)[0]),
r"degrees of freedom":out("contingency_df","Product of row count less one and column count less one.",lambda a:parts(a)[1]),
r"cramer(?:'s|s) v":out("contingency_cramers_v","Square root of chi-square over sample size times min degrees.",lambda a:parts(a)[2],approx=True),
r"expected count matrix under independence":out("contingency_expected","Expected cell count equals row total times column total over total.",lambda a:parts(a)[3],"matrix")}),)
def infer(question,choices):return infer_models(question,choices,MODELS)
