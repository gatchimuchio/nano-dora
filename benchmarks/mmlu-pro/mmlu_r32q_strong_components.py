# SPDX-License-Identifier: Apache-2.0
"""Strong connectivity, transitive reachability and condensation DAG."""
from mmlu_r32q_support import *
def scc(A):
    adj=graph(A);n=len(adj);R=[reachable(adj,i) for i in range(n)]
    groups=[];mapping={}
    for i in range(n):
        if i not in mapping:
            g=tuple(j for j in R[i] if i in R[j]);k=len(groups)
            groups.append(g);mapping.update({j:k for j in g})
    edges={(mapping[i],mapping[j]) for i in range(n) for j in adj[i] if mapping[i]!=mapping[j]}
    src={i for i,j in edges};dst={j for i,j in edges}
    return len(groups),len(edges),len(groups)-len(dst),len(groups)-len(src),tuple(tuple(int(j in R[i]) for j in range(n)) for i in range(n))
MODELS=(model(r"loopless directed graph for strong connectivity analysis",{"A":mat("adjacency matrix")},"strong_components","Mutual reachability partitions vertices; deduplicate condensation edges.",scc,(
("number of strongly connected components","number",False),("number of edges in the condensation graph","number",False),("number of source components","number",False),("number of sink components","number",False),("reflexive transitive closure matrix","matrix",False))),)

def infer(question,choices):return infer_models(question,choices,MODELS)
