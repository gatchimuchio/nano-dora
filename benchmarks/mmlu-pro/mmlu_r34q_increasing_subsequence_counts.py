# SPDX-License-Identifier: Apache-2.0
"""Dynamic programs count strict and weak longest subsequence paths, with index identity."""
from mmlu_r34q_support import *
def calc(v):
    if not v:raise ValueError("nonempty")
    def opt(strict):
        n=len(v);L=[1]*n;C=[1]*n;paths=[(i+1,) for i in range(n)]
        for i in range(n):
            for j in range(i):
                if not (v[j]<v[i] if strict else v[j]<=v[i]):continue
                path=paths[j]+(i+1,)
                if L[j]+1>L[i]:L[i]=L[j]+1;C[i]=C[j];paths[i]=path
                elif L[j]+1==L[i]:C[i]+=C[j];paths[i]=min(paths[i],path)
        m=max(L);idx=[i for i,l in enumerate(L) if l==m]
        return m,sum(C[i] for i in idx),min(paths[i] for i in idx)
    a=opt(True);b=opt(False)
    return a[0],a[1],a[2],b[0],b[1]
MODELS=(model('finite numeric sequence for longest increasing subsequences distinguished by indices',{'v':vec('ordered sequence values')},'increasing_subsequence_counts','Dynamic programs count strict and weak longest subsequence paths, with index identity.',calc,
(('strictly increasing maximum length', 'number', False), ('strict maximum subsequence count', 'number', False), ('lexicographically earliest strict maximum index vector', 'vector', False), ('nondecreasing maximum length', 'number', False), ('nondecreasing maximum subsequence count', 'number', False))),)
def infer(question,choices):return infer_models(question,choices,MODELS)
