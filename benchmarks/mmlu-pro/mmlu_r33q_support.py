# SPDX-License-Identifier: Apache-2.0
"""Independent deterministic typed numerical models for R33."""
from mmlu_r32q_support import *
from mmlu_r31q_support import R31Output
def out(law,trace,f,kind="number",units=(),approx=False):
    return R31Output("r33_"+law,trace,f,kind,tuple(units),approx)
def model(context,fields,law,trace,fn,outputs):
    def select(i):
        def selected(**k):return fn(**k)[i]
        return selected
    return Model(context,fields,{q:out(law+"_"+str(i),trace,select(i),kind,approx=approx) for i,(q,kind,approx) in enumerate(outputs)})
def determinant(a):
    square(a)
    a=[list(row) for row in a];d=F(1);n=len(a)
    for i in range(n):
        j=next((j for j in range(i,n) if a[j][i]),None)
        if j is None:return F(0)
        if i!=j:a[i],a[j]=a[j],a[i];d=-d
        z=a[i][i];d=bounded(d*z)
        for j in range(i+1,n):
            if a[j][i]:
                t=a[j][i]/z
                a[j]=[bounded(v-t*w) for v,w in zip(a[j],a[i])]
    return d
def rank(m):
    scalar_grid(m)
    m=[list(r) for r in m];r=0
    for i in range(len(m[0])):
        j=next((j for j in range(r,len(m)) if m[j][i]),None)
        if j is None:continue
        m[r],m[j]=m[j],m[r];p=m[r][i]
        m[r]=[bounded(x/p) for x in m[r]]
        for j in range(r+1,len(m)):
            c=m[j][i]
            m[j]=[bounded(v-c*w) for v,w in zip(m[j],m[r])]
        r+=1
        if r==len(m):break
    return r
def transpose(m):
    scalar_grid(m)
    return tuple(zip(*m))
def ranks(v):
    a=sorted((x,i) for i,x in enumerate(v));r=[F(0)]*len(v);i=0
    while i<len(a):
        j=i+1
        while j<len(a) and a[j][0]==a[i][0]:j+=1
        k=F(i+1+j,2)
        for _,p in a[i:j]:r[p]=k
        i=j
    return tuple(r)
def binom(n,k):
    return math.comb(n,k) if 0<=k<=n else 0
def choose_prob(n,k,p):
    return binom(n,k)*p**k*(1-p)**(n-k) if 0<=k<=n else F(0)
