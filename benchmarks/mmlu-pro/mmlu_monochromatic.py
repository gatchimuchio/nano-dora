# SPDX-License-Identifier: Apache-2.0
"""Minimum monochromatic triangles, derived from exhaustive degree-bound equality."""
from itertools import combinations
from math import comb
import re
from mmlu_graph import _number


def infer(question, choices):
    q=' '.join(question.casefold().split()).rstrip('.?')
    m=re.fullmatch(r'coloring the edges of a complete graph with ([1-9]\d?) vertices in 2 colors, how many triangles of the same color are there at least',q)
    if not m:return None
    n=int(m[1]);edges=list(combinations(range(n),2))
    # Exhaustion of all colorings is exact for the bounded small case.
    # Every non-monochromatic triangle has precisely two vertices meeting
    # two different edge colors, so sum d(v)(n-1-d(v))/2 counts them.
    if n<=3:return _number(tuple(choices),'monochromatic_min','complete graph with at most three vertices has a triangle-free one-color class pair',0)
    if n>6:return None
    best=comb(n,3)
    for mask in range(1 << len(edges)):
        degrees=[0]*n
        for i,(u,v) in enumerate(edges):
            if mask>>i&1:degrees[u]+=1;degrees[v]+=1
        value=comb(n,3)-sum(d*(n-1-d) for d in degrees)//2
        best=min(best,value)
    return _number(tuple(choices),'monochromatic_min',f'enumerate all 2^{len(edges)} colorings; monochromatic=C(n,3)-sum_v d_v*(n-1-d_v)/2',best)
