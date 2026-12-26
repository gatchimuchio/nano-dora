# SPDX-License-Identifier: Apache-2.0
"""Rank by positive contribution per bottleneck unit and allocate until demand or resource saturates."""
from mmlu_r35q_support import *
def calc(m,r,d,C):
    matching(m,r,d);positive(*r,*m);nonnegative(*d,C);v=[x/y for x,y in zip(m,r)];distinct(v);Q=[F(0)]*len(m);rest=C
    for i in sorted(range(len(m)),key=lambda i:-v[i]):Q[i]=min(d[i],rest/r[i]);rest-=Q[i]*r[i]
    return Q,dot(m,Q),rest,v
MODELS=(model('abstract divisible production product mix with one constrained resource and demand upper bounds',{'m':vec('unit contribution vector'),'r':vec('bottleneck units required per unit vector'),'d':vec('maximum demand units vector'),'C':scalar('available resource units')},'one_bottleneck_continuous_mix','Rank by positive contribution per bottleneck unit and allocate until demand or resource saturates.',calc,
(('optimal product quantities vector', 'vector', False), ('maximum total contribution', 'number', False), ('unused bottleneck capacity', 'number', False), ('contribution per bottleneck unit vector', 'vector', False))),)
def infer(question,choices):return infer_models(question,choices,MODELS)
