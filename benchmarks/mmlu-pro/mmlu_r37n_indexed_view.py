# SPDX-License-Identifier: Apache-2.0
"""Index domain witnesses and reverse edges without changing fact semantics."""
from collections import defaultdict
from mmlu_r32n_kb import View
from mmlu_semantic_features import prepare,witness
class IndexedView(View):
    def __init__(self,graphs):
        super().__init__(graphs)
        self.by_domain=defaultdict(list);self.inverse_by_relation=defaultdict(list)
        for n,rs in self.concepts.items():
            if n not in self.ambiguous:
                for d,c in rs:self.by_domain[d].append((n,c))
        for (r,v),ns in self.inverse.items():self.inverse_by_relation[r].append((v,ns))
        self.child_index=defaultdict(set)
        for n,ps in self.parents.items():
            for p in ps:self.child_index[p].add(n)
    def diagnostic(self,text,choices):
        ns={self.known(c) for c in choices}-{None}
        domains={d for n in ns for d,_ in self.concepts.get(n,())}
        data=prepare(text) if domains else None
        if data is None:return ()
        out=[]
        for d in domains:
            for n,c in self.by_domain[d]:
                if obs:=witness(text,c,prepared=data):out.append((n,d,obs))
        return tuple(sorted(out,key=lambda x:(x[0],x[1])))
    def subjects(self,r,o):
        v=self.resolve(o)
        if not v:return ()
        found=set(self.inverse.get((r,v),()))
        if v not in self.nodes:
            for raw,nodes in self.inverse_by_relation.get(r,()):
                if self.equal(raw,v):found.update(nodes)
        return tuple(sorted(found))
    def step(self,n,r,reverse=False):
        if reverse and r=="category":
            v=self.resolve(n)
            if not v:return ()
            seen={v};todo=[v]
            for x in todo:
                for y in self.child_index[x]:
                    if y not in seen:seen.add(y);todo.append(y)
            return tuple(sorted((seen-{v})&self.nodes))
        return super().step(n,r,reverse)
