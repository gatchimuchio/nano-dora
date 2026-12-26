# SPDX-License-Identifier: Apache-2.0
"""Compute interval mortality conditional on entry and remaining complete person years per surviving entrant."""
from mmlu_r36q_support import *
def calc(l,L,x):
    matching(l,L);l=ints(l,1,10**9);nonnegative(*L)
    if any(a<b for a,b in zip(l,l[1:])):raise ValueError("decreasing surviving count")
    x=integer(x,0,len(l)-1);q=F(l[x]-(l[x+1] if x+1<len(l) else 0),l[x])
    return q,sum(L[x:]),sum(L[x:])/l[x],sum(L)/l[0]
MODELS=(model('hypothetical complete life table with explicit surviving entrants at age intervals and person years lived in intervals',{'l':vec('surviving entry cohort vector'),'L':vec('remaining consecutive interval person years vector'),'x':scalar('specified age interval zero based index')},'period_life_table_stationary_exposure','Compute interval mortality conditional on entry and remaining complete person years per surviving entrant.',calc,
(('specified interval death probability among entrants', 'rate', False), ('total remaining cohort person years from specified interval', 'number', False), ('remaining life expectancy at specified entry age', 'number', False), ('life expectancy from first entry age', 'number', False))),)
def infer(question,choices):return infer_models(question,choices,MODELS)
