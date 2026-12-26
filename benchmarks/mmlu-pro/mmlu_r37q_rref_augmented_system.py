# SPDX-License-Identifier: Apache-2.0
"""Apply deterministic Gauss Jordan pivots and count free parameters and consistency."""
from mmlu_r37q_support import *
def calc(A,b):
    scalar_grid(A)
    if len(b)!=len(A):raise ValueError("rows")
    a=[list(row)+[u] for row,u in zip(A,b)];cols=len(A[0]);k=0
    for j in range(cols):
        p=next((i for i in range(k,len(a)) if a[i][j]),None)
        if p is None:continue
        a[k],a[p]=a[p],a[k];d=a[k][j];a[k]=[bounded(x/d) for x in a[k]]
        for i in range(len(a)):
            if i!=k:
                d=a[i][j];a[i]=[bounded(x-d*y) for x,y in zip(a[i],a[k])]
        k+=1
    bad=any(row[-1] and not any(row[:-1]) for row in a)
    if bad:raise ValueError("inconsistent system")
    return k,cols-k,tuple(tuple(row) for row in a),int(k==cols)
MODELS=(model('rectangular real linear system with augmented matrix and row reduction',{'A':mat('coefficient matrix'),'b':vec('right hand column values')},'rref_augmented_system','Apply deterministic Gauss Jordan pivots and count free parameters and consistency.',calc,(('coefficient rank', 'number', False), ('free variable count', 'number', False), ('consistent augmented reduced row echelon matrix', 'matrix', False), ('unique solution indicator', 'number', False))),)
def infer(question,choices):return infer_models(question,choices,MODELS)
