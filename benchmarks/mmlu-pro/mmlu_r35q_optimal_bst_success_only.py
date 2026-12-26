# SPDX-License-Identifier: Apache-2.0
"""Optimize weighted successful comparison count by interval dynamic programming with no unsuccessful costs."""
from mmlu_r35q_support import *
def calc(w):
    positive(*w);n=len(w)
    if not 1<=n<=25:raise ValueError("key count")
    c={};root={}
    for l in range(1,n+1):
        for i in range(n-l+1):
            j=i+l-1;s=sum(w[i:j+1]);a=[(s+c.get((i,k-1),0)+c.get((k+1,j),0),k) for k in range(i,j+1)];c[i,j],root[i,j]=min(a)
    k=root[0,n-1]
    return c[0,n-1],k+1,c[0,n-1]/sum(w),c.get((0,k-1),0),c.get((k+1,n-1),0)
MODELS=(model('optimal binary search tree over sorted keys with successful search weights only',{'w':vec('ordered successful key weights')},'optimal_bst_success_only','Optimize weighted successful comparison count by interval dynamic programming with no unsuccessful costs.',calc,
(('minimum weighted comparison cost', 'number', False), ('leftmost optimal root key index', 'number', False), ('mean successful comparison count', 'number', False), ('left subtree own weighted cost', 'number', False), ('right subtree own weighted cost', 'number', False))),)
def infer(question,choices):return infer_models(question,choices,MODELS)
