# SPDX-License-Identifier: Apache-2.0
"""Compute neutrality index and alpha estimator with explicit positive denominators."""
from mmlu_r36q_support import *
def calc(Ds,Dn,Ps,Pn):
    Ds=integer(Ds,1);Dn=integer(Dn,1);Ps=integer(Ps,1);Pn=integer(Pn,0);r=F(Dn,Ds);s=F(Pn,Ps);z=s/r
    return r,s,z,1-z
MODELS=(model('hypothetical mcdonald kreitman table with synonymous and nonsynonymous divergence and polymorphism',{'Ds':scalar('synonymous fixed difference count'),'Dn':scalar('nonsynonymous fixed difference count'),'Ps':scalar('synonymous polymorphism count'),'Pn':scalar('nonsynonymous polymorphism count')},'mcdonald_kreitman_alpha','Compute neutrality index and alpha estimator with explicit positive denominators.',calc,
(('divergence nonsynonymous to synonymous ratio', 'number', False), ('polymorphism nonsynonymous to synonymous ratio', 'number', False), ('neutrality index', 'number', False), ('alpha estimate', 'rate', False))),)
def infer(question,choices):return infer_models(question,choices,MODELS)
