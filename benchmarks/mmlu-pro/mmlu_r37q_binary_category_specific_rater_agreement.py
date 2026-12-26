# SPDX-License-Identifier: Apache-2.0
"""Return positive and negative specific agreement and disagreement contrast, not chance-adjusted kappa."""
from mmlu_r37q_support import *
def calc(A):
    scalar_grid(A)
    if len(A)!=2 or len(A[0])!=2:raise ValueError("two categories")
    A=tuple(ints(row,0,10**9) for row in A);a,b=A[0];c,d=A[1];N=a+b+c+d;positive(N,2*a+b+c,2*d+b+c)
    return F(2*d,2*d+b+c),F(2*a,2*a+b+c),F(b-c,N),F(b+c,N)
MODELS=(model('two paired binary coding raters with no reference truth and explicit category counts',{'A':mat('row first rater column second rater count matrix in negative positive order')},'binary_category_specific_rater_agreement','Return positive and negative specific agreement and disagreement contrast, not chance-adjusted kappa.',calc,(('positive category specific agreement', 'rate', False), ('negative category specific agreement', 'rate', False), ('second minus first marginal positive fraction', 'number', False), ('overall disagreement fraction', 'rate', False))),)
def infer(question,choices):return infer_models(question,choices,MODELS)
