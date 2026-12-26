# SPDX-License-Identifier: Apache-2.0
"""Posterior predictive two categorical draws with Dirichlet mixing."""
from mmlu_r33q_support import *
def calc(a,i,j):
    positive(*a)
    i,j=integer(i,1,len(a))-1,integer(j,1,len(a))-1
    if i==j:raise ValueError("distinct specified categories")
    s=sum(a);d=s*(s+1);same=sum(z*(z+1) for z in a)/d
    return a[i]*a[j]/d,2*a[i]*a[j]/d,a[i]*(a[i]+1)/d,same,1-same
MODELS=(model('dirichlet posterior predictive two categorical observations with shared probability vector',{"a":vec("posterior concentration vector"),"i":scalar("first category index"),"j":scalar("second category index")},'dirichlet_pair_predictive','Posterior predictive two categorical draws with Dirichlet mixing.',calc,
(('probability of first category then second category', 'number', False), ('probability of one of each specified category in either order', 'number', False), ('probability of both draws in first category', 'number', False), ('probability of matching draws in any category', 'number', False), ('probability of different draws', 'number', False))),)
def infer(question,choices):return infer_models(question,choices,MODELS)
