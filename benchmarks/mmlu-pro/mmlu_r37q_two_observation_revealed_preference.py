# SPDX-License-Identifier: Apache-2.0
"""Compare each chosen bundle with the alternative at its own observation prices and flag strict revealed preference inconsistency."""
from mmlu_r37q_support import *
def calc(p,q,a,b):
    matching(p,q,a,b);positive(*p,*q);nonnegative(*a,*b)
    d1=dot(p,b)-dot(p,a);d2=dot(q,a)-dot(q,b)
    return d1,d2,int(d1<=0),int(d1<=0 and d2<=0 and (d1<0 or d2<0))
MODELS=(model('two chosen consumption bundles with observed positive prices and no unobserved budget assumptions',{'p':vec('first price vector'),'q':vec('second price vector'),'a':vec('first chosen bundle vector'),'b':vec('second chosen bundle vector')},'two_observation_revealed_preference','Compare each chosen bundle with the alternative at its own observation prices and flag strict revealed preference inconsistency.',calc,(('additional first observation expenditure of alternative', 'number', False), ('additional second observation expenditure of alternative', 'number', False), ('first observation alternative affordable indicator', 'number', False), ('strict revealed preference contradiction indicator', 'number', False))),)
def infer(question,choices):return infer_models(question,choices,MODELS)
