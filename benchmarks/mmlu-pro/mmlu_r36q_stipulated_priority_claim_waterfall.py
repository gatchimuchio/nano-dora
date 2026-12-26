# SPDX-License-Identifier: Apache-2.0
"""Allocate finite fund across priority classes with proportional partial payment within a class."""
from mmlu_r36q_support import *
def calc(a,v,k):
    nonnegative(a,*v);matching(v,k);k=ints(k,0,10000);left=a;pay=[F(0)]*len(v)
    for t in sorted(set(k)):
        ids=[i for i,r in enumerate(k) if r==t];s=sum(v[i] for i in ids)
        if not s:continue
        q=min(left,s)/s
        for i in ids:pay[i]=v[i]*q
        left-=min(left,s)
    return tuple(pay),tuple(x-y for x,y in zip(v,pay)),sum(pay),left
MODELS=(model('hypothetical priority waterfall under explicit rule earlier classes paid before later and same class claims pro rata',{'a':cash('available nonnegative fund'),'v':vec('nonnegative claim face amounts vector'),'k':vec('priority rank vector lower rank earlier')},'stipulated_priority_claim_waterfall','Allocate finite fund across priority classes with proportional partial payment within a class.',calc,
(('claim payment vector in input order', 'vector', False), ('unpaid claim amount vector', 'vector', False), ('total payout', 'number', False), ('unallocated fund remainder', 'number', False))),)
def infer(question,choices):return infer_models(question,choices,MODELS)
