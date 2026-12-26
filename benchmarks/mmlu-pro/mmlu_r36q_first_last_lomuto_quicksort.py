# SPDX-License-Identifier: Apache-2.0
"""Run quicksort and record first pivot index and total strict key comparisons."""
from mmlu_r36q_support import *
def calc(x):
    distinct(x);a=list(x);cs=0;first=None;todo=[(0,len(a)-1)]
    while todo:
        lo,hi=todo.pop()
        if lo>=hi:continue
        k=a[hi];j=lo
        for i in range(lo,hi):
            cs+=1
            if a[i]<k:a[i],a[j]=a[j],a[i];j+=1
        a[j],a[hi]=a[hi],a[j]
        if first is None:first=j
        todo.extend(((j+1,hi),(lo,j-1)))
    if first is None:raise ValueError("no partition")
    return tuple(a),first,cs
MODELS=(model('recursive ascending quicksort with strict lomuto last element pivot and distinct keys',{'x':vec('distinct input key sequence')},'first_last_lomuto_quicksort','Run quicksort and record first pivot index and total strict key comparisons.',calc,
(('sorted key vector', 'vector', False), ('first pivot final zero based index', 'number', False), ('total strict pivot comparison count', 'number', False))),)
def infer(question,choices):return infer_models(question,choices,MODELS)
