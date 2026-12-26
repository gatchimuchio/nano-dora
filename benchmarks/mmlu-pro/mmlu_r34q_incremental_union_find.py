# SPDX-License-Identifier: Apache-2.0
"""Track successful and redundant unions and query final component structure."""
from mmlu_r34q_support import *
def calc(n,E,s):
    n=integer(n,1,10000);s=integer(s,1,n);scalar_grid(E)
    if len(E[0])!=2:raise ValueError("union endpoints")
    p=list(range(n+1));size=[1]*(n+1)
    def root(i):
        while p[i]!=i:
            p[i]=p[p[i]];i=p[i]
        return i
    ok=0
    for a,b in E:
        i=root(integer(a,1,n));j=root(integer(b,1,n))
        if i!=j:
            if size[i]<size[j]:i,j=j,i
            p[j]=i;size[i]+=size[j];ok+=1
    return ok,len(E)-ok,n-ok,size[root(s)],max(size[i] for i in range(1,n+1) if p[i]==i)
MODELS=(model('undirected incremental union operations on initially isolated one based vertices',{'n':scalar('initial vertex count'),'E':mat('ordered union endpoint pair matrix'),'s':scalar('queried vertex id')},'incremental_union_find','Track successful and redundant unions and query final component structure.',calc,
(('successful merge count', 'number', False), ('redundant union count', 'number', False), ('final connected component count', 'number', False), ('queried vertex component size', 'number', False), ('maximum final component size', 'number', False))),)
def infer(question,choices):return infer_models(question,choices,MODELS)
