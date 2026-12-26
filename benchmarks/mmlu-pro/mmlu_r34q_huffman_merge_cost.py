# SPDX-License-Identifier: Apache-2.0
"""Repeatedly merge two minimum weights; sum merge weights gives optimal weighted path length."""
from mmlu_r34q_support import *
def calc(w):
    import heapq
    if len(w)<2:raise ValueError("at least two symbols")
    positive(*w)
    h=list(w);heapq.heapify(h);c=F(0);k=0
    while len(h)>1:
        x=heapq.heappop(h)+heapq.heappop(h);heapq.heappush(h,x);c+=x;k+=1
    return c,c/sum(w),h[0],k,len(w)+k
MODELS=(model('binary huffman coding of positive symbol weights for unrestricted prefix codes',{'w':vec('symbol weights')},'huffman_merge_cost','Repeatedly merge two minimum weights; sum merge weights gives optimal weighted path length.',calc,
(('optimal weighted external path length', 'number', False), ('optimal average codeword length', 'number', False), ('root weight', 'number', False), ('internal merge count', 'number', False), ('total node count', 'number', False))),)
def infer(question,choices):return infer_models(question,choices,MODELS)
