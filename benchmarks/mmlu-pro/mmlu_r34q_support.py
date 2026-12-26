# SPDX-License-Identifier: Apache-2.0
"""Independent typed exact or explicitly rounded R34 numerical proof outputs."""
from mmlu_r33q_support import *
from mmlu_r31q_support import R31Output

def model(context,fields,law,trace,fn,outputs):
    def select(i):
        def selected(**k):return fn(**k)[i]
        return selected
    return Model(context,fields,{q:R31Output("r34_"+law+"_"+str(i),trace,select(i),kind,(),approx) for i,(q,kind,approx) in enumerate(outputs)})

def ordered(a):
    if not a or any(x>y for x,y in zip(a,a[1:])):raise ValueError("ordered nonempty sequence")

def distinct(a):
    if len(set(a))!=len(a):raise ValueError("unique sequence required")

def sym_matrix(a):
    square(a)
    if any(a[i][j]!=a[j][i] for i in range(len(a)) for j in range(i)):raise ValueError("symmetric matrix")

def finite_product(values):
    p=F(1)
    for x in values:p=bounded(p*x)
    return p
