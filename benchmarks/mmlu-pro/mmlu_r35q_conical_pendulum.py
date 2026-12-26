# SPDX-License-Identifier: Apache-2.0
"""Force equilibrium and circular motion determine tension and radial acceleration."""
from mmlu_r35q_support import *
def calc(m,g,L,c):
    positive(m,g,L,c)
    if c>=1:raise ValueError("nondegenerate circular motion")
    s=sqrt(1-c*c);r=L*s;T=m*g/c;a=g*s/c
    return r,T,a,g/(L*c),a*r
MODELS=(model('steady ideal conical pendulum with string angle cosine from vertical',{'m':scalar('bob mass kilograms'),'g':scalar('gravitational acceleration metres per second squared'),'L':scalar('string length metres'),'c':scalar('cosine of angle from vertical')},'conical_pendulum','Force equilibrium and circular motion determine tension and radial acceleration.',calc,
(('horizontal orbital radius metres', 'number', False), ('string tension newtons', 'number', False), ('centripetal acceleration metres per second squared', 'number', False), ('angular speed squared', 'number', False), ('tangential speed squared', 'number', False))),)
def infer(question,choices):return infer_models(question,choices,MODELS)
