# SPDX-License-Identifier: Apache-2.0
"""Trace deterministic binary search, counting inspected elements and insertion boundary."""
from mmlu_r35q_support import *
def calc(v,x):
    ordered(v);distinct(v);lo=0;hi=len(v)-1;seen=[];found=-1
    while lo<=hi:
        i=(lo+hi)//2;seen.append(i+1)
        if v[i]==x:found=i+1;lo=i;break
        if v[i]<x:lo=i+1
        else:hi=i-1
    return len(seen),tuple(seen),found,lo+1
MODELS=(model('ascending distinct sorted vector with exact binary search floor midpoint',{'v':vec('sorted key vector'),'x':scalar('search target key')},'binary_search_comparison','Trace deterministic binary search, counting inspected elements and insertion boundary.',calc,
(('number of inspected elements', 'number', False), ('inspected one based index sequence', 'vector', False), ('found one based index or minus one', 'number', False), ('lower bound insertion index one based', 'number', False))),)
def infer(question,choices):return infer_models(question,choices,MODELS)
