# SPDX-License-Identifier: Apache-2.0
"""Conservative graph dispatch by declared subject or candidate identity."""
from mmlu_concept_graph import _normal,_term
from mmlu_knowledge_relations import norm,node
from mmlu_r37_graphs import GRAPHS_R37,GRAPH_READERS
from collections import defaultdict
_CONCEPT=defaultdict(set);_ENTITY=defaultdict(set)
for i,g in enumerate(GRAPHS_R37):
    for c in g.items:
        for x in (c.name,*c.aliases):_CONCEPT[x].add(i)
    for e in getattr(g,"entities",()):
        for x in (e.name,*e.aliases):_ENTITY[x].add(i)
def selected_graph_readers(q,choices):
    cq,eq=_normal(q),norm(q);ids=set()
    for c in choices:
        ids.update(_CONCEPT.get(_term(c),()))
        ids.update(_ENTITY.get(node(c),()))
    for x,ii in _CONCEPT.items():
        if x in cq:ids.update(ii)
    for x,ii in _ENTITY.items():
        if x in eq:ids.update(ii)
    return tuple(GRAPH_READERS[i] for i in sorted(ids))
