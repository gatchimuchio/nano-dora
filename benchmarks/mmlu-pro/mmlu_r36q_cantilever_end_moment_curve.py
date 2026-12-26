# SPDX-License-Identifier: Apache-2.0
"""Pure end moment produces constant curvature and parabolic deflection in Euler-Bernoulli theory."""
from mmlu_r36q_support import *
def calc(M,L,E,I,x):
    positive(L,E,I)
    if not 0<=x<=L:raise ValueError("beam coordinate")
    k=M/(E*I)
    return k,k*x,k*x*x/2,k*L,k*L*L/2
MODELS=(model('small deflection prismatic linear elastic cantilever carrying only a tip applied moment',{'M':scalar('signed end moment newton meters'),'L':scalar('cantilever length meters'),'E':scalar('young modulus pascals'),'I':scalar('second moment of area meters fourth'),'x':scalar('measurement distance from fixed end meters')},'cantilever_end_moment_curve','Pure end moment produces constant curvature and parabolic deflection in Euler-Bernoulli theory.',calc,
(('signed beam curvature reciprocal meters', 'number', False), ('slope at specified point radians', 'number', False), ('deflection at specified point meters', 'number', False), ('tip slope radians', 'number', False), ('tip deflection meters', 'number', False))),)
def infer(question,choices):return infer_models(question,choices,MODELS)
