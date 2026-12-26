# SPDX-License-Identifier: Apache-2.0
"""Use independent ionic migration contributions and normalized transference numbers, with electroneutrality checked."""
from mmlu_r36q_support import *
def calc(c,z,u,F0):
    matching(c,z,u);nonnegative(*c);positive(*u,F0);z=ints(z,-10,10)
    if not all(z) or dot(c,z)!=0:raise ValueError("ionic charge balance")
    k=tuple(F0*x*abs(y)*v for x,y,v in zip(c,z,u));s=sum(k);positive(s)
    return k,s,tuple(x/s for x in k),sum(k[i] for i,y in enumerate(z) if y>0)/s
MODELS=(model('ideal dilute electrolyte with explicit ion concentration charge magnitudes and electrical mobilities',{'c':vec('per ion molar concentration vector'),'z':vec('signed valence vector'),'u':vec('positive electrical mobility vector'),'F0':scalar('faraday constant in consistent units')},'electrolyte_mobility_transference','Use independent ionic migration contributions and normalized transference numbers, with electroneutrality checked.',calc,
(('individual conductivity contribution vector', 'vector', False), ('total electrical conductivity', 'number', False), ('ion transference number vector', 'vector', False), ('total cation transference fraction', 'rate', False))),)
def infer(question,choices):return infer_models(question,choices,MODELS)
