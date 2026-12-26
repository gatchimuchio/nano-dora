# SPDX-License-Identifier: Apache-2.0
"""Apply marginal tiers to distinct sales quantities under stipulated fictional terms."""
from mmlu_r37q_support import *
def calc(n0,p,k,a,b):
    n0=integer(n0,0,10**9);k=integer(k,0,10**9);positive(p);probability(a,b);positive(n0)
    x=min(n0,k)*p*a;y=max(0,n0-k)*p*b
    return x,y,x+y,(x+y)/(n0*p)
MODELS=(model('fictional contract with explicitly stated two tier marginal royalty schedule and threshold units',{'n0':scalar('total sold unit count'),'p':scalar('uniform sale price per unit'),'k':scalar('unit volume threshold'),'a':scalar('lower tier royalty fraction'),'b':scalar('higher tier marginal royalty fraction')},'hypothetical_contract_volume_tier_royalty','Apply marginal tiers to distinct sales quantities under stipulated fictional terms.',calc,(('lower tier royalty amount', 'number', False), ('higher tier royalty amount', 'number', False), ('total royalty amount', 'number', False), ('effective aggregate royalty fraction', 'rate', False))),)
def infer(question,choices):return infer_models(question,choices,MODELS)
