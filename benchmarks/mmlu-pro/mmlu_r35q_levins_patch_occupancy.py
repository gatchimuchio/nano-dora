# SPDX-License-Identifier: Apache-2.0
"""Occupancy derivative is cp(1-p)-ep and positive equilibrium requires colonization greater than extinction."""
from mmlu_r35q_support import *
def calc(c,e,p,N):
    positive(c,e);probability(p);N=integer(N,1,1000000)
    if c<=e:raise ValueError("positive equilibrium regime")
    q=1-e/c;a=c*p*(1-p);b=e*p
    return q,N*q,a,b,a-b
MODELS=(model('homogeneous abstract levins metapopulation with colonization proportional to occupied and vacant fractions',{'c':scalar('colonization coefficient per year'),'e':scalar('extinction coefficient per year'),'p':rate('current occupied patch fraction'),'N':scalar('habitat patch count')},'levins_patch_occupancy','Occupancy derivative is cp(1-p)-ep and positive equilibrium requires colonization greater than extinction.',calc,
(('positive equilibrium occupied fraction', 'rate', False), ('equilibrium expected occupied patch count', 'number', False), ('current colonization rate in fraction per year', 'number', False), ('current extinction rate in fraction per year', 'number', False), ('current net occupancy increase per year', 'number', False))),)
def infer(question,choices):return infer_models(question,choices,MODELS)
