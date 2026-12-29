# SPDX-License-Identifier: Apache-2.0
"""Independent mathematics and computing models for explicit finite observations."""
from mmlu_r39q_support import *
MODELS=[]
def add(*a):MODELS.append(declare(*a))

# MATHEMATICS
def hadamard(x):
    n=len(x)
    if n>128 or not n or n&(n-1):raise ValueError("positive power-of-two length")
    y=list(x);h=1
    while h<n:
        for i in range(0,n,2*h):
            for j in range(i,i+h):
                a,b=y[j],y[j+h];y[j],y[j+h]=bounded(a+b),bounded(a-b)
        h*=2
    return tuple(y),sum(a*a for a in y)
add("unnormalized sylvester walsh hadamard transform in natural recursive order",
    {"x":V("input coefficient vector")}, "walsh_hadamard_transform",
    "Apply successive sum-and-difference butterflies; compute squared transform norm.",
    hadamard,(vv("transform coefficient vector"),"squared transform norm"))

def simplex(x,s):
    nonnegative(s)
    if not x:raise ValueError("no components")
    if not s:
        # The projection is unique; the Lagrange threshold need not be.
        return (F(0),)*len(x),None,sum(a*a for a in x)
    u=sorted(x,reverse=True)
    rho=max(i for i in range(1,len(u)+1) if u[i-1]>(sum(u[:i])-s)/i)
    theta=(sum(u[:rho])-s)/rho
    y=tuple(max(F(0),a-theta) for a in x)
    if sum(y)!=s:raise ValueError("inconsistent projection")
    return y,theta,sum((a-b)**2 for a,b in zip(x,y))
add("euclidean projection onto nonnegative simplex with specified total mass",
    {"x":V("unconstrained coordinate vector"),"s":S("simplex mass")},
    "euclidean_simplex_projection","Determine the active set and subtract the threshold preserving nonnegative total mass.",
    simplex,(vv("projected coordinate vector"),"common threshold","squared projection distance"))

def cauchy(x,y):
    same_length(x,y)
    if len(x)>16:raise ValueError("determinant dimension")
    xn=yn=F(1);den=F(1)
    for i in range(len(x)):
        for j in range(i+1,len(x)):
            xn=bounded(xn*(x[j]-x[i]));yn=bounded(yn*(y[j]-y[i]))
        for b in y:
            nz(x[i]+b);den=bounded(den*(x[i]+b))
    return bounded(xn*yn/den),
add("square cauchy matrix whose entry is reciprocal of row parameter plus column parameter",
    {"x":V("row parameter vector"),"y":V("column parameter vector")},
    "cauchy_determinant","Use the Cauchy determinant product of parameter differences divided by all pairwise sums.",
    cauchy,("determinant",))

def differences(x):
    if not x or len(x)>64:raise ValueError("finite difference table bound")
    leading=[];trailing=[]
    while x:
        leading.append(x[0]);trailing.append(x[-1])
        x=tuple(bounded(b-a) for a,b in zip(x,x[1:]))
    # The identically zero polynomial has no ordinary nonnegative degree.
    degree=max((i for i,a in enumerate(leading) if a),default=None)
    return tuple(leading),degree,sum(trailing)
add("newton forward equally spaced finite difference interpolation using all observations",
    {"x":V("consecutive sample value vector")},
    "newton_difference_table","Successively difference the sample table; predict the next sample from the trailing differences.",
    differences,(vv("leading difference vector"),"minimum interpolating polynomial degree","next predicted sample value"))

# COMPUTER SCIENCE
def rle(x):
    runs=[];lengths=[]
    for a in x:
        if runs and runs[-1]==a:lengths[-1]+=1
        else:runs.append(a);lengths.append(1)
    return tuple(runs),tuple(lengths),len(runs)
add("lossless run length encoding of consecutive equal symbols",
    {"x":V("input symbol sequence")}, "run_length_encode",
    "Coalesce maximal adjacent equal-valued runs; preserve ordered run symbols and exact multiplicities.",
    rle,(vv("run symbol vector"),vv("run length vector"),"run count"))

def heap_insert(x,v):
    if any(x[(i-1)//2]>x[i] for i in range(1,len(x))):raise ValueError("not a min heap")
    a=list(x)+[v];i=len(a)-1;swaps=0
    while i:
        p=(i-1)//2
        if a[p]<=a[i]:break
        a[p],a[i]=a[i],a[p];swaps+=1;i=p
    return tuple(a),swaps,i
add("binary min heap stored in level order with insertion by upward sifting",
    {"x":V("initial heap vector"),"v":S("inserted key")},
    "binary_min_heap_insert","Validate initial heap, insert at next leaf and exchange only with larger parents.",
    heap_insert,(vv("resulting heap vector"),"swap count","final zero based position of inserted key"))

def quadratic_probe(size,occupied,start):
    n=integer(size,1,1024);used=set(integral_vector(occupied,0,n-1));start=integer(start,0,n-1)
    if len(used)!=len(occupied):raise ValueError("duplicate occupied slot")
    seen=[];vis=set()
    for i in range(n):
        p=(start+i*i)%n
        if p in vis:continue
        vis.add(p);seen.append(p)
        if p not in used:return p,len(seen),tuple(seen)
    raise ValueError("available slot not reachable")
add("hash table insertion using quadratic probe offsets with each repeated slot skipped",
    {"size":S("table slot count"),"occupied":V("occupied slot vector"),"start":S("initial hash slot")},
    "quadratic_probe_insertion","Generate distinct reachable slots in quadratic-offset order and test occupation.",
    quadratic_probe,("inserted slot","distinct inspected slot count",vv("inspected slot vector")))

def unsigned_varint(v):
    n=integer(v,0,2**64-1);a=[]
    while n>=128:a.append((n&127)|128);n>>=7
    a.append(n)
    return tuple(a),len(a)
add("unsigned base 128 little endian variable length integer encoding with high continuation bit",
    {"v":S("nonnegative integer value")},
    "unsigned_varint_encoding","Emit consecutive low seven-bit chunks with high continuation bits except for final byte.",
    unsigned_varint,(vv("encoded decimal byte vector"),"encoded byte count"))
