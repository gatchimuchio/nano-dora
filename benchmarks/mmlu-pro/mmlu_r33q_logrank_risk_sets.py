# SPDX-License-Identifier: Apache-2.0
"""Educational two-group log-rank statistic with stipulated risk sets and event counts."""
from mmlu_r33q_support import *
def calc(n,m,a,b):
    matching(n,m,a,b);n,m,a,b=map(ints,(n,m,a,b));positive(*n,*m)
    e=F(0);v=F(0)
    for i,(x,y,d,f) in enumerate(zip(n,m,a,b)):
        if d>x or f>y or i and (x>n[i-1]-a[i-1] or y>m[i-1]-b[i-1]):raise ValueError("closed cohort")
        N=x+y;D=d+f;e+=F(x*D,N);v+=F(x*y*D*(N-D),N*N*(N-1))
    positive(v);o=sum(a);u=o-e
    return o,e,u,v,u*u/v
MODELS=(model('closed cohort two group log rank test at observed event times with no delayed entry',{"n":vec("first group risk set sizes"),"m":vec("second group risk set sizes"),"a":vec("first group events"),"b":vec("second group events")},'logrank_risk_sets','Educational two-group log-rank statistic with stipulated risk sets and event counts.',calc,
(('first group total observed events', 'number', False), ('first group total expected events under null', 'number', False), ('first group observed minus expected events', 'number', False), ('total log rank variance', 'number', False), ('log rank chi square statistic', 'number', False))),)
def infer(question,choices):return infer_models(question,choices,MODELS)
