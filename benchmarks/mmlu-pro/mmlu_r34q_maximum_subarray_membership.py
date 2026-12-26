# SPDX-License-Identifier: Apache-2.0
"""Enumerate bounded contiguous nonempty sums; preserve all maximizers, ties and earliest lexicographic interval."""
from mmlu_r34q_support import *
def calc(v):
    if not v:raise ValueError("nonempty sequence")
    best=None;winners=[]
    for i in range(len(v)):
        s=F(0)
        for j in range(i,len(v)):
            s+=v[j]
            if best is None or s>best:best=s;winners=[(i+1,j+1)]
            elif s==best:winners.append((i+1,j+1))
    L=[b-a+1 for a,b in winners]
    return best,len(winners),min(L),max(L),min(winners)
MODELS=(model('nonempty contiguous subarray maximum sum with one based inclusive indices',{'v':vec('ordered signed values')},'maximum_subarray_membership','Enumerate bounded contiguous nonempty sums; preserve all maximizers, ties and earliest lexicographic interval.',calc,
(('largest contiguous nonempty sum', 'number', False), ('number of maximizing intervals', 'number', False), ('shortest maximizing interval length', 'number', False), ('longest maximizing interval length', 'number', False), ('lexicographically earliest maximizing interval indices', 'vector', False))),)
def infer(question,choices):return infer_models(question,choices,MODELS)
