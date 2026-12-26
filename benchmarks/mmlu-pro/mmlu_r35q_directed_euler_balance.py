# SPDX-License-Identifier: Apache-2.0
"""Check weak connectivity of nonisolated vertices and in-out balance necessary and sufficient for Euler traversal."""
from mmlu_r35q_support import *
def calc(A):
    square(A);n=len(A);a=tuple(ints(r,0,10000) for r in A);out=tuple(sum(r) for r in a);inc=tuple(sum(a[i][j] for i in range(n)) for j in range(n));d=tuple(x-y for x,y in zip(out,inc));V={i for i in range(n) if out[i]+inc[i]}
    if not V:raise ValueError("nonempty edge set")
    g=tuple(tuple(j for j in range(n) if a[i][j] or a[j][i]) for i in range(n))
    connected=V<=reachable(g,min(V));balanced=all(x==0 for x in d);trail=sorted(x for x in d if x)!=[-1,1]
    kind="euler circuit exists" if connected and balanced else ("open euler trail exists" if connected and not trail else "no euler traversal")
    return out,inc,d,sum(out),kind
MODELS=(model('finite directed multigraph with arc multiplicities and euler trail possibility',{'A':mat('ordered arc multiplicity matrix')},'directed_euler_balance','Check weak connectivity of nonisolated vertices and in-out balance necessary and sufficient for Euler traversal.',calc,
(('outdegree vector', 'vector', False), ('indegree vector', 'vector', False), ('outdegree minus indegree vector', 'vector', False), ('directed arc count', 'number', False), ('euler traversal classification', 'label', False))),)
def infer(question,choices):return infer_models(question,choices,MODELS)
