# SPDX-License-Identifier: Apache-2.0
"""Floyd-style bottom-up deterministic sift-down and one subsequent minimum extraction."""
from mmlu_r34q_support import *
def calc(v):
    if len(v)<2:raise ValueError("at least two heap entries")
    a=list(v)
    def sift(i):
        k=0
        while 2*i+1<len(a):
            j=2*i+1
            if j+1<len(a) and a[j+1]<a[j]:j+=1
            if a[i]<=a[j]:break
            a[i],a[j]=a[j],a[i];i=j;k+=1
        return k
    sw=sum(sift(i) for i in range(len(a)//2-1,-1,-1));h=tuple(a);r=a[0];a[0]=a.pop();post=sift(0)
    return h,sw,r,tuple(a),post
MODELS=(model('bottom up binary min heap construction with left child preferred on equal minima',{'v':vec('level order input array')},'bottom_up_min_heap','Floyd-style bottom-up deterministic sift-down and one subsequent minimum extraction.',calc,
(('constructed heap level order array', 'vector', False), ('construction swap count', 'number', False), ('first extracted minimum', 'number', False), ('heap array after extracting first minimum', 'vector', False), ('restoration swap count after extraction', 'number', False))),)
def infer(question,choices):return infer_models(question,choices,MODELS)
