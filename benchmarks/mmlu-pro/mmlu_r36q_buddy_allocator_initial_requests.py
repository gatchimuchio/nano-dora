# SPDX-License-Identifier: Apache-2.0
"""Allocate requests with smallest power-of-two block and lowest-address splitting, count internal waste."""
from mmlu_r36q_support import *
def calc(t,x):
    t=integer(t,1,2**24);x=ints(x,1,t)
    if t&(t-1):raise ValueError("power of two region")
    free=[(t,0)];used=[];addresses=[]
    for s in x:
        k=1<<(s-1).bit_length()
        cand=[w for w in free if w[0]>=k]
        if not cand:raise ValueError("allocation failure")
        w,a=min(cand);free.remove((w,a))
        while w>k:w//=2;free.append((w,a+w))
        used.append(w);addresses.append(a)
    return tuple(addresses),tuple(used),sum(used)-sum(x),t-sum(used)
MODELS=(model('binary buddy allocation using smallest fitting block and lowest address ties starting with single free power of two block and no deallocation',{'t':scalar('total power of two memory units'),'x':vec('ordered allocation size vector')},'buddy_allocator_initial_requests','Allocate requests with smallest power-of-two block and lowest-address splitting, count internal waste.',calc,
(('allocation start address vector', 'vector', False), ('reserved block size vector', 'vector', False), ('internal fragmentation units', 'number', False), ('unallocated memory units', 'number', False))),)
def infer(question,choices):return infer_models(question,choices,MODELS)
