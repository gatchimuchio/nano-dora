# SPDX-License-Identifier: Apache-2.0
"""Evaluate hash candidates and independently verify equal symbol sequences to count false hash matches."""
from mmlu_r34q_support import *
def calc(s,p,b,m):
    s=ints(s,0,10**9);p=ints(p,0,10**9);b=integer(b,2,10**9);m=integer(m,2,10**9)
    if not p or len(p)>len(s):raise ValueError("pattern length")
    def h(seq):
        a=0
        for x in seq:a=(a*b+x)%m
        return a
    target=h(p);c=0;idx=[]
    for i in range(len(s)-len(p)+1):
        q=s[i:i+len(p)]
        if h(q)==target:
            c+=1
            if q==p:idx.append(i+1)
    return target,c,len(idx),c-len(idx),tuple(idx)
MODELS=(model('rabin karp exact symbol matching with specified polynomial hash base and modulus',{'s':vec('text symbol sequence'),'p':vec('pattern symbol sequence'),'b':scalar('hash base'),'m':scalar('hash modulus')},'rabin_karp_collisions','Evaluate hash candidates and independently verify equal symbol sequences to count false hash matches.',calc,
(('pattern hash residue', 'number', False), ('substring hash candidate count', 'number', False), ('verified match count', 'number', False), ('false hash match count', 'number', False), ('verified one based occurrence start positions', 'vector', False))),)
def infer(question,choices):return infer_models(question,choices,MODELS)
