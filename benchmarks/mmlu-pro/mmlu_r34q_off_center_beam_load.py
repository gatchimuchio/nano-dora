# SPDX-License-Identifier: Apache-2.0
"""Static reactions, moment and Euler-Bernoulli deflection at the actual applied load position."""
from mmlu_r34q_support import *
def calc(l,a,p,e):
    positive(l,a,p,e);b=l-a;positive(b)
    L=p*b/l;R=p*a/l;M=p*a*b/l;d=p*a*a*b*b/(3*e*l)
    return L,R,M,d,p*d/2
MODELS=(model('theoretical simply supported prismatic beam with one eccentric downward point force in consistent units',{'l':scalar('beam span'),'a':scalar('load distance from left support'),'p':scalar('downward point force'),'e':scalar('flexural rigidity')},'off_center_beam_load','Static reactions, moment and Euler-Bernoulli deflection at the actual applied load position.',calc,
(('left reaction', 'number', False), ('right reaction', 'number', False), ('maximum bending moment magnitude', 'number', False), ('downward deflection at the load position', 'number', False), ('elastic strain energy', 'number', False))),)
def infer(question,choices):return infer_models(question,choices,MODELS)
