# SPDX-License-Identifier: Apache-2.0
"""Sum losing and surplus winning votes, compute signed wasted share gap under specified integer threshold convention."""
from mmlu_r36q_support import *
def calc(a,b):
    matching(a,b);a=ints(a,0,10**7);b=ints(b,0,10**7);s=sum(a)+sum(b);positive(s)
    if any(x==y for x,y in zip(a,b)):raise ValueError("district tie")
    wa=wb=sa=0
    for x,y in zip(a,b):
        t=(x+y)//2+1
        if x>y:wa+=x-t;wb+=y;sa+=1
        else:wa+=x;wb+=y-t
    return wa,wb,F(wb-wa,s),F(sum(a),s),F(sa,len(a))
MODELS=(model('hypothetical two party single winner district election with no ties wasted winning votes above integer majority threshold',{'a':vec('party a district vote count vector'),'b':vec('party b district vote count vector')},'district_wasted_vote_efficiency_gap','Sum losing and surplus winning votes, compute signed wasted share gap under specified integer threshold convention.',calc,
(('party a total wasted votes', 'number', False), ('party b total wasted votes', 'number', False), ('party b minus party a wasted vote fraction', 'number', False), ('party a total vote share', 'rate', False), ('party a seat share', 'rate', False))),)
def infer(question,choices):return infer_models(question,choices,MODELS)
