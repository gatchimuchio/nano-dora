# SPDX-License-Identifier: Apache-2.0
"""Unordered integer partitions with constrained part size."""
from mmlu_r32q_support import *
def partition(n,k):
    n=integer(n,0,1000);k=integer(k,1,1000)
    unrestricted=[0]*(n+1);unrestricted[0]=1;distinct=unrestricted[:];exact=[0]*(n+1);exact[0]=1
    for j in range(1,min(k,n)+1):
        for s in range(j,n+1):unrestricted[s]+=unrestricted[s-j]
        for s in range(n,j-1,-1):distinct[s]+=distinct[s-j]
    # conjugation identifies largest part k with exactly k positive parts.
    return unrestricted[n],distinct[n],unrestricted[n]-(count(n,k-1)),count(n,n)
def count(n,k):
    d=[0]*(n+1);d[0]=1
    for j in range(1,min(n,k)+1):
        for s in range(j,n+1):d[s]+=d[s-j]
    return d[n]
MODELS=(model(r"unordered integer partitions of a nonnegative integer",{"n":scalar("target integer"),"k":scalar("specified positive part bound")},"integer_partition","Generating-function coefficient by exact dynamic programming.",partition,(
("number with largest part at most the bound","number",False),("number of distinct-part partitions with largest part at most the bound","number",False),("number with exactly the specified number of positive parts","number",False),("total number of partitions without restrictions","number",False))),)

def infer(question,choices):return infer_models(question,choices,MODELS)
