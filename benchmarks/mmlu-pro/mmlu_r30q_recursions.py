# SPDX-License-Identifier: Apache-2.0
"""Linear recurrences and explicit recurrence-tree expansion."""
from mmlu_r30q_support import *

def recurrence(c,x,n,what):
    k=len(c);n=integer(n,0,2000)
    if k!=len(x) or k>20:raise ValueError("matched initial sequence and coefficients required")
    a=list(x)
    for i in range(k,n+1):
        a.append(sum(c[j]*a[i-1-j] for j in range(k)))
        if abs(a[-1])>10**18 or a[-1].denominator>10**18:raise ValueError("bounded output")
    return a[n] if what=="term" else sum(a[:n+1])

def recursive_calls(b,d,kind):
    b=integer(b,1,100);d=integer(d,0,100)
    return b**d if kind=="leaves" else (sum(b**i for i in range(d+1)))

def divide_tree(a,b,n,c,t,kind):
    a=integer(a,1,100);b=integer(b,2,100);n=integer(n,1,10**12)
    nonnegative(c,t)
    depth=0;size=n
    while size>1:
        if size%b:raise ValueError("exact power of subdivision factor")
        size//=b;depth+=1
    if kind=="calls":return sum(a**i for i in range(depth+1))
    # T(n)=a*T(n/b)+c*n, T(1)=t
    return a**depth*t+sum(c*(n//b**i)*a**i for i in range(depth))

MODELS=(
 Model(r"homogeneous linear recurrence with zero-based terms",{"c":vec("coefficients in most-recent-first order|recurrence coefficients in most-recent-first order"),"x":vec("initial consecutive terms"),"n":scalar("target index|term index")},{
 r"(?:target |indexed )?term":out("linear_recurrence_term","forward recurrence with full specified initial state",lambda **v:recurrence(**v,what="term")),
 r"sum through the target index":out("linear_recurrence_sum","sum initial and recursively generated terms through target index",lambda **v:recurrence(**v,what="sum"))}),
 Model(r"complete recursive call tree",{"b":scalar("branching factor"),"d":scalar("depth|maximum depth")},{
 r"leaf count|number of leaves":out("recursion_leaf_count","each node has fixed branching factor until declared depth",lambda **v:recursive_calls(**v,kind="leaves")),
 r"total nodes|total calls|number of calls":out("recursion_node_count","sum exact integer layer counts from depth 0 through terminal depth",lambda **v:recursive_calls(**v,kind="nodes"))}),
 Model(r"divide-and-conquer recurrence t\(n\)=a\*t\(n/b\)\+c\*n with t\(1\)=t",{"a":scalar("a"),"b":scalar("b"),"n":scalar("n"),"c":scalar("c"),"t":scalar("t")},{
 r"t\(n\)|total cost":out("divide_conquer_cost","sum per-level work plus base costs on the complete recursion tree",lambda **v:divide_tree(**v,kind="cost")),
 r"total recursive calls including root":out("divide_conquer_calls","complete recursion tree node-count",lambda **v:divide_tree(**v,kind="calls"))})
)
def infer(question,choices):return infer_models(question,choices,MODELS)
