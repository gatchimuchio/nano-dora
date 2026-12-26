# SPDX-License-Identifier: Apache-2.0
"""A composed typed knowledge view; only explicit directed edges are usable."""
from functools import lru_cache
from collections import defaultdict
from mmlu_r31n_kb import Roles,term
from mmlu_ontology_registry import GRAPHS,NEW_GRAPHS
from mmlu_r30_graphs import GRAPHS_R30
from mmlu_r31_graphs import GRAPHS_R31
from mmlu_r31n_role_queries import ROLES as R31_ROLES,VERBS as R31_VERBS
from mmlu_r30n_relation import alt,WH,KIND
ROLES={**R31_ROLES,"main role":"function","primary role":"function",
       "functional role":"function","ultimate product":"product","end result":"effect",
       "starting material":"input","geographical location":"location",
       "historical period":"era","publication year":"year","date of publication":"year",
       "classification":"category","category":"category","parent class":"category",
       "higher category":"category","type":"category","direct class":"category",
       "measure unit":"unit","component part":"component","unit used":"unit",
       "direction of movement":"direction","river basin":"drainage"}
VERBS={**R31_VERBS,"belongs to the category":"category","is a type of":"category",
       "is a kind of":"category","is a member of":"category","belongs to":"category",
       "is composed in":"language","was originally authored in":"language",
       "was created in":"year","has its seat in":"seat","drains into":"drainage",
       "is a constituent of":"part of","was formed from":"precursor",
       "is a constituent part of":"part of","is derived from":"precursor"}
R=alt(ROLES);V=alt(VERBS)
class View(Roles):
    def __init__(self,graphs):
        super().__init__(graphs)
        self.reverse=defaultdict(set)
        for (n,r),values in self.facts.items():
            for v in values:self.reverse[r,v].add(n)
        for n,ps in self.parents.items():
            for p in ps:self.reverse["category",p].add(n)
    def step(self,n,r,reverse=False):
        if reverse:
            if r=="category":
                n=self.resolve(n)
                return tuple(sorted(x for x in self.nodes if self.path(x,n))) if n else ()
            return self.role_subjects(r,n)
        if r=="category":
            v=self.known(n);return tuple(sorted(self.parents[v])) if v else ()
        return self.values(n,r)
    def chain(self,start,edges):
        x=self.resolve(start)
        if not x:return ()
        rows={(x,)}
        for r,rev in edges:
            nxt={(*p,v) for p in rows for v in self.step(p[-1],r,rev) if v not in p}
            if not nxt or len(nxt)>800:return ()
            rows=nxt
        return tuple(sorted(rows))
    def select_values(self,choices,vals,r=None):
        return self.role_select(choices,vals,r) if r else self.select(choices,vals)
@lru_cache(maxsize=1)
def kb():
    from mmlu_r32_graphs import GRAPHS_R32
    return View((*GRAPHS,*NEW_GRAPHS,*GRAPHS_R30,*GRAPHS_R31,*GRAPHS_R32))
