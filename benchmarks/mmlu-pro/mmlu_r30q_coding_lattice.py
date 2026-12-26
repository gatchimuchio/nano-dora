# SPDX-License-Identifier: Apache-2.0
"""Finite binary linear codes and parity-check decoding relationships."""
from mmlu_r30q_support import *

def bits(x):
    if any(v not in (0,1) for v in x):raise ValueError("binary vector required")
    return tuple(int(v) for v in x)

def encode(g,u):
    u=bits(u);g=tuple(bits(row) for row in g)
    if len(g)!=len(u) or not g or len(g[0])<len(g):raise ValueError("generator size")
    return tuple(sum(x*y for x,y in zip(u,col))%2 for col in zip(*g))

def syndrome(h,r):
    r=bits(r);h=tuple(bits(row) for row in h)
    if not h or len(r)!=len(h[0]):raise ValueError("parity-check size")
    return tuple(sum(x*y for x,y in zip(row,r))%2 for row in h)

def rank(g):
    a=[list(bits(row)) for row in g];r=0
    for j in range(len(a[0])):
        p=next((i for i in range(r,len(a)) if a[i][j]),None)
        if p is None:continue
        a[r],a[p]=a[p],a[r]
        for k in range(r+1,len(a)):
            if a[k][j]:a[k]=[x^y for x,y in zip(a[k],a[r])]
        r+=1
    return r

def distance(g,kind):
    k=len(g)
    if not 1<=k<=14 or rank(g)!=k:raise ValueError("small full rank generator required")
    if kind=="dimension":return k
    if kind=="cardinality":return 2**k
    # Pack each generator row as a bit vector. Gray-code traversal flips
    # exactly one generator row at a time and avoids repeated validation.
    rows=[sum(int(b)<<j for j,b in enumerate(row)) for row in g]
    dist=len(g[0]);codeword=prev=0
    for x in range(1,2**k):
        gray=x^(x>>1)
        changed=gray^prev
        codeword^=rows[changed.bit_length()-1]
        prev=gray
        dist=min(dist,codeword.bit_count())
    return dist if kind=="distance" else (dist-1)//2

MODELS=(
 Model(r"binary linear block code over gf\(2\) with row-message convention",{"g":mat("generator matrix"),"u":vec("message bits|message vector")},{
 r"encoded codeword|codeword bits":out("binary_linear_encode","modulo-two multiplication of message row vector by generator matrix",encode,kind="vector")}),
 Model(r"binary linear code over gf\(2\)",{"h":mat("parity-check matrix"),"r":vec("received bits|received vector")},{
 r"syndrome vector|syndrome":out("binary_linear_syndrome","multiply parity-check rows by received column vector modulo two",syndrome,kind="vector")}),
 Model(r"binary linear block code over gf\(2\) from a full row rank generator",{"g":mat("generator matrix")},{
 r"minimum hamming distance":out("binary_linear_distance","enumerate nonzero binary messages, encode, and minimize Hamming weight",lambda **v:distance(**v,kind="distance")),
 r"maximum guaranteed correctable bit errors":out("binary_linear_correction","floor((minimum distance-1)/2)",lambda **v:distance(**v,kind="correct")),
 r"number of codewords":out("binary_linear_cardinality","2 raised to dimension of full-rank generator row space",lambda **v:distance(**v,kind="cardinality")),
 r"code dimension":out("binary_linear_dimension","finite-field Gaussian elimination rank of generator",lambda **v:distance(**v,kind="dimension"))})
)
def infer(question,choices):return infer_models(question,choices,MODELS)
