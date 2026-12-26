# SPDX-License-Identifier: Apache-2.0
"""Compute slenderness, Euler buckling critical load, and critical stress from section properties."""
from mmlu_r36q_support import *
def calc(L,K,E,A,I):
    positive(L,K,E,A,I);r=sqrt(I/A);le=K*L;p=math.pi**2*E*I/(le*le)
    return le,r,le/r,p,p/A
MODELS=(model('ideal pin ended equivalent elastic column euler buckling with explicit effective length factor',{'L':scalar('physical length meters'),'K':scalar('effective length factor'),'E':scalar('young modulus pascals'),'A':scalar('cross section area square meters'),'I':scalar('least area moment of inertia meters fourth')},'euler_column_effective_length','Compute slenderness, Euler buckling critical load, and critical stress from section properties.',calc,
(('effective buckling length meters', 'number', False), ('least radius of gyration meters', 'number', True), ('slenderness ratio', 'number', True), ('ideal euler critical load newtons', 'number', True), ('ideal euler critical compressive stress pascals', 'number', True))),)
def infer(question,choices):return infer_models(question,choices,MODELS)
