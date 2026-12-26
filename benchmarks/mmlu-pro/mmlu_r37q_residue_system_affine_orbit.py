# SPDX-License-Identifier: Apache-2.0
"""Track residues until first repeat and distinguish transient and cycle."""
from mmlu_r37q_support import *
def calc(a,b,m,x):
    m=integer(m,2,10000);a=integer(a,-10**7,10**7);b=integer(b,-10**7,10**7);x=integer(x,0,m-1)
    seen={};order=[]
    while x not in seen:
        seen[x]=len(order);order.append(x);x=(a*x+b)%m
    return seen[x],len(order)-seen[x],x,len(order)
MODELS=(model('finite affine iteration on a residue class with orbit cycle detection',{'a':scalar('multiplicative parameter'),'b':scalar('additive parameter'),'m':scalar('positive modulus'),'x':scalar('initial integer residue')},'residue_system_affine_orbit','Track residues until first repeat and distinguish transient and cycle.',calc,(('transient length', 'number', False), ('cycle length', 'number', False), ('first repeated residue', 'number', False), ('distinct visited residue count', 'number', False))),)
def infer(question,choices):return infer_models(question,choices,MODELS)
