# SPDX-License-Identifier: Apache-2.0
"""For static queued requests compare FCFS, shortest-seek with lower-cylinder ties, and ascending LOOK."""
from mmlu_r34q_support import *
def calc(h,q):
    h=integer(h,0,10**6);q=ints(q,0,10**6)
    if not q:raise ValueError("nonempty queue")
    def move(order):return sum(abs(x-y) for x,y in zip((h,*order),order))
    pending=list(q);sst=[];u=h
    while pending:
        v=min(pending,key=lambda x:(abs(x-u),x));pending.remove(v);sst.append(v);u=v
    look=sorted(x for x in q if x>=h)+sorted((x for x in q if x<h),reverse=True)
    return move(q),move(sst),move(look),tuple(sst),tuple(look)
MODELS=(model('static disk request scheduling with initial cylinder and ascending look direction',{'h':scalar('initial head cylinder'),'q':vec('ordered request cylinders')},'disk_head_policies','For static queued requests compare FCFS, shortest-seek with lower-cylinder ties, and ascending LOOK.',calc,
(('first come first served total cylinder travel', 'number', False), ('shortest seek first total cylinder travel', 'number', False), ('ascending look total cylinder travel', 'number', False), ('shortest seek first service order', 'vector', False), ('ascending look service order', 'vector', False))),)
def infer(question,choices):return infer_models(question,choices,MODELS)
