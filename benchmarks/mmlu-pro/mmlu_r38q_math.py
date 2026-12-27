# SPDX-License-Identifier: Apache-2.0
"""Independent mathematics, statistics and computer-science model families."""
from mmlu_r38q_support import *
import heapq
MODELS=[]
def add(*args):MODELS.append(declare(*args))

def gershgorin(a):
    square(a)
    radii=tuple(sum(abs(x) for j,x in enumerate(row) if i!=j) for i,row in enumerate(a))
    lo=tuple(a[i][i]-r for i,r in enumerate(radii));hi=tuple(a[i][i]+r for i,r in enumerate(radii))
    return radii,min(lo),max(hi)
add("real square matrix with gershgorin row discs",{"a":Mx("matrix|coefficient matrix")},"gershgorin",
    "Row sum of absolute off-diagonal coefficients bounds each eigenvalue disc.",gershgorin,
    (("row disc radii","vector"),"global lower real bound","global upper real bound"))

def diag_dominance(a):
    square(a);n=len(a)
    v=tuple(abs(a[i][i])-sum(abs(a[i][j]) for j in range(n) if i!=j) for i in range(n))
    return min(v),int(all(x>0 for x in v)),int(all(x>=0 for x in v))
add("matrix under diagonal dominance test",{"a":Mx("matrix|coefficient matrix")},"diagonal_dominance",
    "Compare absolute diagonal against all off-diagonal magnitudes independently.",diag_dominance,
    ("minimum dominance margin","strict row dominance indicator","weak row dominance indicator"))

def polynomial_interval(c,x):
    if not c or len(c)>20:raise ValueError("degree budget")
    deriv=tuple(i*v for i,v in enumerate(c) if i)
    p=sum(v*pow_bounded(x,i) for i,v in enumerate(c))
    dp=sum(v*pow_bounded(x,i) for i,v in enumerate(deriv))
    dd=sum(i*v*pow_bounded(x,i-1) for i,v in enumerate(deriv) if i)
    return p,dp,dd
add("polynomial with ascending coefficient order at one evaluation point",
    {"c":V("coefficient vector|ascending coefficients"),"x":S("evaluation point|point")},
    "polynomial_value_derivatives","Horner-equivalent sum of each monomial and differentiated monomial.",polynomial_interval,
    ("polynomial value","first derivative","second derivative"))

def quadratic_form(a,x):
    square(a)
    if len(a)!=len(x):raise ValueError("matrix-vector length")
    sym=all(a[i][j]==a[j][i] for i in range(len(a)) for j in range(len(a)))
    av=tuple(dot(row,x) for row in a)
    return dot(x,av),av,int(sym)
add("finite real quadratic form with explicit coefficient matrix",{"a":Mx("matrix|coefficient matrix"),"x":V("vector|argument vector")},"quadratic_form_real",
    "Compute matrix-vector product and then bilinear contraction.",quadratic_form,
    ("quadratic form value",("matrix vector product","vector"),"symmetric matrix indicator"))

def gambler_ruin(n,i,p):
    n=integer(n,1,50);i=integer(i,0,n);probability(p)
    if i==0:return F(0),F(1)
    if i==n:return F(1),F(0)
    if p==0:v=F(0)
    elif p==1:v=F(1)
    elif p==F(1,2):v=F(i,n)
    else:
        r=(1-p)/p;v=(1-pow_bounded(r,i))/(1-pow_bounded(r,n))
    return v,1-v
add("finite gambler ruin walk with independent unit steps and absorbing endpoints",{"n":S("upper endpoint|upper boundary"),"i":S("initial position|starting position"),"p":rate_fraction("upward step probability|up probability")},
    "gambler_ruin_probabilities","Solve finite biased random walk absorption recurrence.",gambler_ruin,("upper absorption probability","lower absorption probability"))

def coupon(p):
    from itertools import combinations
    total_prob(p);positive(*p)
    if not 1<=len(p)<=12:raise ValueError("subset budget")
    expected=sum((1 if k%2 else -1)/sum(c) for k in range(1,len(p)+1) for c in combinations(p,k))
    return expected
add("nonuniform independent coupon draw process until all distinct categories observed",{"p":V("coupon category probability vector|category probabilities")},
    "coupon_nonuniform_expectation","Inclusion-exclusion of missing-category events gives the expected completion waiting time.",lambda p:(coupon(p),),
    ("expected draws to collect all categories",))

def nonidentical_success(p,r):
    probability(*p)
    if not p or len(p)>100:raise ValueError("trial count")
    r=integer(r,1,len(p));d=[F(1)]+[F(0)]*(r-1);first=[]
    for a in p:
        first.append(d[-1]*a)
        d=[d[i]*(1-a)+(d[i-1]*a if i else 0) for i in range(r)]
    return tuple(first),sum(first),1-sum(first)
add("independent binary trials with nonidentical success probabilities and stopping at stated success count",
    {"p":V("ordered success probability vector"),"r":S("required success count|success target")},
    "nonidentical_success_stopping","Dynamic program for remaining paths with exactly k successes; terminal transitions give first stopping times.",nonidentical_success,
    (("completion probability by individual trial","vector"),"completion probability by final trial","probability target not attained"))

def jackknife(values):
    if len(values)<2:raise ValueError("sample count")
    n=len(values);theta=mean(values);est=tuple((sum(values)-x)/(n-1) for x in values)
    bias=(n-1)*(mean(est)-theta)
    return est,bias,F(n-1,n)*sumsq(est)
add("delete one jackknife for sample mean",{"values":V("sample values|sample vector")},
    "jackknife_mean","Compute each leave-one-out mean; jackknife bias and squared standard error follow.",jackknife,
    (("leave one out estimates","vector"),"jackknife bias estimate","jackknife variance estimate"))

def randomized_response(n,y,p):
    n=integer(n,1,1000000);y=integer(y,0,n);probability(p);nz(2*p-1)
    observed=F(y,n);estimate=(observed-(1-p))/(2*p-1)
    between(estimate,0,1)
    return estimate,observed*(1-observed)/(n*(2*p-1)**2)
add("binary randomized response survey with truth probability and otherwise flipped answer",
    {"n":S("respondent count|sample count"),"y":S("reported yes count|yes reports"),"p":rate_fraction("truth reporting probability")},
    "randomized_response_binary","Invert q=p*prevalence+(1-p)*(1-prevalence); propagate binomial variance.",randomized_response,
    ("estimated true yes fraction","estimated prevalence variance"))

def z_values(v):
    ints(v,0,100000)
    if not v:raise ValueError("empty sequence")
    z=[len(v)]+[0]*(len(v)-1);l=r=0
    for i in range(1,len(v)):
        if i<=r:z[i]=min(r-i+1,z[i-l])
        while i+z[i]<len(v) and v[z[i]]==v[i+z[i]]:z[i]+=1
        if i+z[i]-1>r:l,r=i,i+z[i]-1
    return tuple(z),max(z[1:],default=0),sum(z[1:])
add("integer symbol sequence under z algorithm with initial z value equal to sequence length",
    {"v":V("input symbol sequence|symbol vector")},
    "z_prefix_match_array","Maintain rightmost prefix-equivalence box; extend exact matches from sequence symbols.",z_values,
    (("z array vector","vector"),"longest noninitial prefix match","sum of noninitial prefix match lengths"))

def lcs_substring(a,b):
    ints(a);ints(b)
    if not a or not b:raise ValueError("empty sequence")
    d=[0]*(len(b)+1);best=0;count=0
    for x in a:
        s=[0]*(len(b)+1)
        for j,y in enumerate(b,1):
            if x==y:
                s[j]=d[j-1]+1
                if s[j]>best:best=s[j];count=1
                elif s[j]==best:count+=1
        d=s
    return best,count
add("two finite integer symbol sequences for longest common contiguous substring",{"a":V("first sequence"),"b":V("second sequence")},
    "longest_common_substring","Dynamic programming for contiguous match suffixes, reset on mismatch.",lcs_substring,
    ("longest common substring length","maximum positive length occurrence pair count"))

def tree_encode(a):
    adj=[set(v) for v in graph(a,undirected=True)];n=len(adj)
    if n<3 or sum(map(len,adj))!=2*(n-1) or len(reachable(adj,0))!=n:raise ValueError("connected tree required")
    seq=[]
    for _ in range(n-2):
        leaf=min(i for i,v in enumerate(adj) if len(v)==1)
        parent=next(iter(adj[leaf]));seq.append(parent);adj[parent].remove(leaf);adj[leaf].clear()
    return tuple(seq),len(seq)
add("zero indexed tree encoded into prufer sequence by removing lowest labeled leaf",
    {"a":Mx("tree adjacency matrix|adjacency matrix")},
    "tree_to_prufer","Validate undirected connected acyclic tree, then remove minimum leaf and record parent.",tree_encode,
    (("prufer sequence","vector"),"prufer sequence length"))

def selection_sort(a):
    if not a:raise ValueError("empty input")
    a=list(a);comparisons=swaps=0
    for i in range(len(a)-1):
        j=i
        for k in range(i+1,len(a)):
            comparisons+=1
            if a[k]<a[j]:j=k
        if j!=i:a[i],a[j]=a[j],a[i];swaps+=1
    return tuple(a),comparisons,swaps
add("ascending selection sort with first minimum and only distinct position swaps",{"a":V("input sequence|input vector")},
    "selection_sort_trace","Trace explicit minimum search and in-place swap operations.",selection_sort,
    (("sorted sequence","vector"),"comparison count","swap count"))

def bellman_negative(a,s):
    square(a);n=len(a);s=integer(s,0,n-1)
    # Zero means absent; diagonal is required zero.
    if any(a[i][i] for i in range(n)):raise ValueError("no self loops")
    d=[None]*n;d[s]=F(0)
    edges=[(i,j,a[i][j]) for i in range(n) for j in range(n) if a[i][j]]
    for _ in range(n-1):
        e=d[:]
        for i,j,w in edges:
            if d[i] is not None and (e[j] is None or d[i]+w<e[j]):e[j]=bounded(d[i]+w)
        d=e
    cycle=any(d[i] is not None and (d[j] is None or d[i]+w<d[j]) for i,j,w in edges)
    return int(cycle),sum(x is not None for x in d)
add("weighted directed graph with absent edges encoded by zero and signed nonzero weights",{"a":Mx("edge weight matrix"),"s":S("source vertex")},
    "reachable_negative_cycle","Bellman recurrence and an additional relaxation detect a reachable negative cycle.",bellman_negative,
    ("reachable negative cycle indicator","reachable vertex count"))

def huffman_dary(w,d):
    positive(*w);d=integer(d,2,12)
    if len(w)<2:raise ValueError("need two or more symbols")
    q=list(w);dummy=(1-len(q))%(d-1);q.extend(F(0) for _ in range(dummy))
    heapq.heapify(q);total=0;merges=0
    while len(q)>1:
        z=sum(heapq.heappop(q) for _ in range(d));total+=z;heapq.heappush(q,z);merges+=1
    return total,total/sum(w),dummy,merges
add("d ary huffman coding with positive symbol weights and zero weight padding",
    {"w":V("symbol weight vector|symbol weights"),"d":S("code alphabet arity")},
    "huffman_d_ary","Pad to a full d-ary tree; repeatedly merge the d least weights.",huffman_dary,
    ("weighted code length","mean codeword length","dummy leaf count","merge count"))

def set_overlap(a,b):
    a=set(ints(a,0,10000000));b=set(ints(b,0,10000000));u=a|b;i=a&b
    if not u:raise ValueError("empty union")
    return len(i),len(u),F(len(i),len(u)),F(2*len(i),len(a)+len(b))
add("sets of integer feature identifiers with duplicates ignored",{"a":V("first feature labels"),"b":V("second feature labels")},
    "set_similarity_coefficients","Set intersection, union, Jaccard and Dice use unique identifiers.",set_overlap,
    ("intersection cardinality","union cardinality","jaccard similarity","dice similarity"))

MODELS=tuple(MODELS)
