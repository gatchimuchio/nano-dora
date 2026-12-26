# SPDX-License-Identifier: Apache-2.0
"""Combine pairwise coprime congruences via modular inverses and evaluate representatives."""
from mmlu_r34q_support import *
def calc(a,m,z):
    matching(a,m);m=ints(m,2,10000);a=ints(a,0,10000);z=integer(z,0,1000)
    if any(x>=y for x,y in zip(a,m)) or any(math.gcd(x,y)!=1 for i,x in enumerate(m) for y in m[:i]):raise ValueError("coprime normalized congruences")
    P=math.prod(m)
    if P>10**15:raise ValueError("modulus budget")
    x=sum(r*(P//b)*pow(P//b,-1,b) for r,b in zip(a,m))%P
    return x,P,x+z*P,x-P
MODELS=(model('finite chinese remainder system with pairwise coprime positive moduli',{'a':vec('ordered residues'),'m':vec('corresponding moduli'),'z':scalar('nonnegative representative index')},'crt_coprime','Combine pairwise coprime congruences via modular inverses and evaluate representatives.',calc,
(('least nonnegative solution', 'number', False), ('combined modulus', 'number', False), ('solution with specified representative index', 'number', False), ('largest negative solution', 'number', False))),)
def infer(question,choices):return infer_models(question,choices,MODELS)
