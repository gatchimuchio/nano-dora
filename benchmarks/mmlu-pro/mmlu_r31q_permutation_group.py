# SPDX-License-Identifier: Apache-2.0
"""Permutation cycle decomposition, composition and exact powers."""
from mmlu_r31q_support import *
def permutation(p):
    n=len(p)
    if not 1<=n<=100:raise ValueError("permutation size")
    p=tuple(integer(x,1,n) for x in p)
    if len(set(p))!=n:raise ValueError("bijection required")
    return p
def cycles(p):
    p=permutation(p);n=len(p);seen=set();out=[]
    for i in range(1,n+1):
        if i in seen:continue
        c=[];j=i
        while j not in seen:
            seen.add(j);c.append(j);j=p[j-1]
        out.append(c)
    return out
def power(p,k):
    k=integer(k,-10**9,10**9);c=cycles(p);r=[0]*len(p)
    for a in c:
        for i,x in enumerate(a):r[x-1]=a[(i+k)%len(a)]
    return tuple(r)
def order(p):return math.lcm(*(len(c) for c in cycles(p)))
def compose(p,q):
    p,q=permutation(p),permutation(q);matching(p,q)
    return tuple(p[x-1] for x in q)
MODELS=(
 Model(r"permutation of a finite set in one-based image notation",{"p":vec("image list|permutation images|images")},{
 r"order of (?:the )?permutation|permutation order":out("permutation_order","LCM of disjoint cycle lengths",order),
 r"number of disjoint cycles including fixed points":out("permutation_cycle_count","trace disjoint orbits of the bijection",lambda p:len(cycles(p))),
 r"sign of (?:the )?permutation|permutation sign":out("permutation_sign","sign is (-1)^(n-cycle count)",lambda p:(-1)**(len(p)-len(cycles(p)))),
 r"inverse image list|inverse permutation images":out("permutation_inverse","reverse each disjoint cycle",lambda p:power(p,F(-1)),"vector")}),
 Model(r"integer power of a permutation in one-based image notation",{"p":vec("image list|permutation images"),"k":scalar("exponent|power")},{
 r"powered permutation images|resulting image list":out("permutation_power","cyclic shifts within disjoint cycles by exponent modulo cycle length",power,"vector")}),
 Model(r"composition of one-based permutations applying q first and p second",{"p":vec("p|p images"),"q":vec("q|q images")},{
 r"composite image list|composition images":out("permutation_compose","for each i evaluate p(q(i))",compose,"vector")})
)
def infer(question,choices):return infer_models(question,choices,MODELS)
