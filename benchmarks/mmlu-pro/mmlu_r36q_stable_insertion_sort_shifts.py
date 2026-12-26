# SPDX-License-Identifier: Apache-2.0
"""Simulate insertion sort and count key comparisons, shifts, and output sequence."""
from mmlu_r36q_support import *
def calc(x):
    a=list(x);comp=sh=0
    for i in range(1,len(a)):
        k=a[i];j=i-1
        while j>=0:
            comp+=1
            if a[j]<=k:break
            a[j+1]=a[j];sh+=1;j-=1
        a[j+1]=k
    return tuple(a),comp,sh
MODELS=(model('stable ascending insertion sort of scalar keys with key comparisons only',{'x':vec('input key sequence')},'stable_insertion_sort_shifts','Simulate insertion sort and count key comparisons, shifts, and output sequence.',calc,
(('sorted key vector', 'vector', False), ('key comparison count', 'number', False), ('rightward shift count', 'number', False))),)
def infer(question,choices):return infer_models(question,choices,MODELS)
