# SPDX-License-Identifier: Apache-2.0
"""General nonnegative Leslie age-structured population projection."""
from mmlu_r31q_support import *
def project(a,p,t):
    n=len(a);matching(a[0],p)
    if n!=len(p) or n==0 or n>8 or any(x<0 for row in a for x in row):raise ValueError("square nonnegative matrix")
    nonnegative(*p);positive(sum(p));integer(t,0,50)
    for i in range(1,n):
        for j,v in enumerate(a[i]):
            if (j!=i-1 and v) or v>1:raise ValueError("Leslie subdiagonal survival")
    initial=sum(p);now=p
    for _ in range(int(t)):now=[bounded(dot(row,now)) for row in a]
    total=sum(now)
    return now,total,total/initial
MODELS=(Model(r"discrete age structured leslie population model with fertility in first row and survival on subdiagonal",{
"a":mat("leslie projection matrix"),"p":vec("initial age class population vector"),"t":scalar("number of projection steps")},{
q:out("leslie_projection_"+str(i),"Iteratively apply Leslie matrix to initial age vector; compare final total to initial.",lambda i=i,**k:project(**k)[i],kind) for i,(q,kind) in enumerate((("final age class population vector","vector"),("final total population","number"),("final to initial total population ratio","number")))}),)
def infer(question,choices):return infer_models(question,choices,MODELS)
