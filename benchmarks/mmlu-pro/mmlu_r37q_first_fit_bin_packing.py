# SPDX-License-Identifier: Apache-2.0
"""Scan previously opened bins in their creation order and select the first that fits."""
from mmlu_r37q_support import *
def calc(a,c):
    positive(*a,c)
    if not a or any(x>c for x in a):raise ValueError("oversized item")
    bins=[];assign=[]
    for x in a:
        j=next((j for j,y in enumerate(bins) if y+x<=c),len(bins))
        if j==len(bins):bins.append(F(0))
        bins[j]+=x;assign.append(j)
    return len(bins),tuple(bins),tuple(assign),len(bins)*c-sum(a)
MODELS=(model('online first fit bin packing of indivisible items in given order',{'a':vec('ordered positive item sizes'),'c':scalar('bin capacity')},'first_fit_bin_packing','Scan previously opened bins in their creation order and select the first that fits.',calc,(('first fit bin count', 'number', False), ('occupied size per bin vector', 'vector', False), ('zero based selected bin vector', 'vector', False), ('total unused capacity', 'number', False))),)
def infer(question,choices):return infer_models(question,choices,MODELS)
