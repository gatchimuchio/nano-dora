# SPDX-License-Identifier: Apache-2.0
"""Merge sorted subarrays, count strict inversions and actual key comparisons."""
from mmlu_r36q_support import *
def calc(x):
    def f(v):
        if len(v)<=1:return v,0,0
        a,c,h=f(v[:len(v)//2]);b,d,k=f(v[len(v)//2:]);i=j=0;w=[]
        while i<len(a) and j<len(b):
            h+=1
            if a[i]<=b[j]:w.append(a[i]);i+=1
            else:w.append(b[j]);j+=1;c+=len(a)-i
        return tuple(w)+a[i:]+b[j:],c+d,h+k
    return f(tuple(x))
MODELS=(model('recursive top down merge sort dividing at floor half with stable left tie choice',{'x':vec('input key sequence')},'stable_merge_sort_inversions','Merge sorted subarrays, count strict inversions and actual key comparisons.',calc,
(('sorted key vector', 'vector', False), ('strict inversion count', 'number', False), ('total merge key comparisons', 'number', False))),)
def infer(question,choices):return infer_models(question,choices,MODELS)
