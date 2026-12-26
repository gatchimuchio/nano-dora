# SPDX-License-Identifier: Apache-2.0
"""Normalized dot product yields Pianka overlap and inverse concentration gives effective used resource count."""
from mmlu_r35q_support import *
def calc(a,b):
    matching(a,b);total_prob(a);total_prob(b);A=dot(a,a);B=dot(b,b);z=dot(a,b)
    return z,z/sqrt(A*B),1/A,1/B,sum(min(x,y) for x,y in zip(a,b))
MODELS=(model('two abstract populations with categorical proportional resource use vectors',{'a':vec('first population resource use fractions vector'),'b':vec('second population resource use fractions vector')},'pianka_ecological_overlap','Normalized dot product yields Pianka overlap and inverse concentration gives effective used resource count.',calc,
(('resource use cross product sum', 'number', False), ('pianka normalized niche overlap', 'number', False), ('first population effective resource count', 'number', False), ('second population effective resource count', 'number', False), ('shared resource use mass', 'rate', False))),)
def infer(question,choices):return infer_models(question,choices,MODELS)
