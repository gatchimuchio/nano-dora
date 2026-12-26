# SPDX-License-Identifier: Apache-2.0
"""maximum bipartite matching and minimum complete assignment cost."""
from mmlu_r31q_support import *
def matching_size(edges):
    if any(v not in (0,1) for row in edges for v in row):raise ValueError("binary incidence")
    right=[-1]*len(edges[0])
    def augment(i,seen):
        for j,val in enumerate(edges[i]):
            if not val or j in seen:continue
            seen.add(j)
            if right[j]<0 or augment(right[j],seen):right[j]=i;return True
        return False
    return sum(augment(i,set()) for i in range(len(edges)))
def assignment(cost):
    n=len(cost)
    if len(cost[0])!=n or n>12:raise ValueError("square assignment budget")
    dp={0:0}
    for row in cost:
        new={}
        for mask,sofar in dp.items():
            for j,val in enumerate(row):
                if mask>>j&1:continue
                u=mask|1<<j;v=sofar+val
                if u not in new or v<new[u]:new[u]=v
        dp=new
    return dp[(1<<n)-1]
MODELS=(
Model(r"unweighted bipartite graph with rows as left vertices and columns as right vertices",{"edges":mat("binary edge incidence matrix")},{
r"maximum matching cardinality":out("bipartite_match","compute augmenting paths until maximum matching.",matching_size),
r"minimum vertex cover cardinality":out("konig_cover","konig theorem equates minimum bipartite vertex cover with maximum matching.",matching_size)}),
Model(r"complete one-to-one minimum cost assignment problem",{"cost":mat("square assignment cost matrix")},{
r"minimum total assignment cost":out("assignment_dp","dynamic program over subsets of assigned columns.",assignment)}))
def infer(question,choices):return infer_models(question,choices,MODELS)
