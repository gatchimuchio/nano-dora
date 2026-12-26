# SPDX-License-Identifier: Apache-2.0
"""Flux equality yields equilibrium richness and first-order relaxation around equilibrium."""
from mmlu_r35q_support import *
def calc(P,a,b,N):
    P=integer(P,1,1000000);N=integer(N,0,P);positive(a,b);eq=P*a/(a+b)
    return eq,eq*b,a*(P-N),b*N,a*(P-N)-b*N,1/(a+b)
MODELS=(model('abstract island species richness with immigration linear in absent pool and extinction linear in present richness',{'P':scalar('regional species pool count'),'a':scalar('immigration coefficient per absent species per year'),'b':scalar('extinction coefficient per present species per year'),'N':scalar('present island species count')},'linear_island_biogeography','Flux equality yields equilibrium richness and first-order relaxation around equilibrium.',calc,
(('equilibrium island species richness', 'number', False), ('equilibrium species turnover per year', 'number', False), ('current immigration flux per year', 'number', False), ('current extinction flux per year', 'number', False), ('current net richness change per year', 'number', False), ('relaxation time constant years', 'number', False))),)
def infer(question,choices):return infer_models(question,choices,MODELS)
