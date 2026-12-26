# SPDX-License-Identifier: Apache-2.0
"""Use total capture exposure divided by recaptures across repeated sampling, validating compatible counts."""
from mmlu_r37q_support import *
def calc(a,b,c):
    matching(a,b,c);a=ints(a,0,1000000);b=ints(b,1,1000000);c=ints(c,0,1000000)
    if any(z>min(x,y) for x,y,z in zip(a,b,c)) or not sum(c):raise ValueError("incompatible recapture counts")
    W=dot(a,b);return F(W,sum(c)),W,sum(c),sum(b)-sum(c)
MODELS=(model('abstract closed population repeated marking census schnabel estimator with stipulated marked animals at each capture',{'a':vec('marked present before each sampling vector'),'b':vec('caught count per sampling vector'),'c':vec('already marked recapture count vector')},'closed_multiple_recapture_schnabel','Use total capture exposure divided by recaptures across repeated sampling, validating compatible counts.',calc,(('schnabel population estimate', 'number', False), ('total marked capture exposure', 'number', False), ('total recapture count', 'number', False), ('total newly encountered animals', 'number', False))),)
def infer(question,choices):return infer_models(question,choices,MODELS)
