# SPDX-License-Identifier: Apache-2.0
"""Bounded typed concept and entity joins; only declared facts are evidence."""
from collections import defaultdict
from functools import lru_cache
import re
from mmlu_model_support import clean
from mmlu_semantic_features import equivalent, witness, prepare
from mmlu_ontology_registry import GRAPHS, NEW_GRAPHS


def term(s):
    return re.sub(r"^(?:a|an|the) ", "", clean(s).replace("’", "'")).strip(" :;,\"'")

class Knowledge:
    def __init__(self, graphs):
        self.graphs=tuple(graphs)
        self.concepts=defaultdict(list)
        self.entities=defaultdict(list)
        self.aliases=defaultdict(set)
        for g in graphs:
            for c in g.items:
                n=term(c.name);self.concepts[n].append((g.domain,c))
                for a in (c.name,*c.aliases):self.aliases[term(a)].add(n)
            for e in getattr(g,"entities",()):
                n=term(e.name);self.entities[n].append((g.domain,e))
                for a in (e.name,*e.aliases):self.aliases[term(a)].add(n)
        self.nodes=set(self.concepts)|set(self.entities)
        # A duplicate canonical concept might represent two distinct senses.
        # A concept and historical entity with the same name may share identity,
        # but their relation types remain separate.
        self.ambiguous={n for n,v in self.concepts.items() if len(v)>1}|{n for n,v in self.entities.items() if len(v)>1}
        self.facts=defaultdict(set);self.parents=defaultdict(set)
        for n,records in self.concepts.items():
            if n in self.ambiguous:continue
            for _,c in records:
                for r,o in c.relations:self._add(n,r,o)
                for p in c.parents:
                    v=self.resolve(p)
                    if v and v!=n:self.parents[n].add(v)
        for n,records in self.entities.items():
            if n in self.ambiguous:continue
            for _,e in records:
                for r,vs in e.facts:
                    for o in vs:self._add(n,r,o)
        self.inverse=defaultdict(set)
        for (n,r),vs in self.facts.items():
            for v in vs:self.inverse[r,v].add(n)
    def _add(self,n,r,o):
        v=self.resolve(o)
        if v:self.facts[n,r].add(v)
    def resolve(self,s):
        p=term(s);vs=self.aliases.get(p)
        if vs:
            if len(vs)!=1:return None
            p=next(iter(vs))
        return None if not p or p in self.ambiguous else p
    def known(self,s):
        p=self.resolve(s)
        return p if p in self.nodes else None
    def values(self,s,r):
        n=self.known(s)
        return tuple(sorted(self.facts.get((n,r),()))) if n else ()
    def equal(self,a,b):
        x,y=self.resolve(a),self.resolve(b)
        if not x or not y:return False
        if x==y:return True
        if x in self.nodes or y in self.nodes:return False
        # Inflection and infinitive representation only, not free synonymy.
        return equivalent(re.sub(r"^to ","",x),re.sub(r"^to ","",y))
    def select(self,choices,vals):
        vs=tuple(vals)
        hits=[i for i,c in enumerate(choices) if any(self.equal(c,v) for v in vs)]
        return hits[0] if len(hits)==1 else None
    def holds(self,s,r,o):
        return any(self.equal(v,o) for v in self.values(s,r))
    def subjects(self,r,o):
        v=self.resolve(o)
        if not v:return ()
        found=set(self.inverse.get((r,v),()))
        if v not in self.nodes:
            for (relation,raw),nodes in self.inverse.items():
                if relation==r and self.equal(raw,v):found.update(nodes)
        return tuple(sorted(found))
    def path(self,n,p):
        n,p=self.known(n),self.resolve(p)
        if not n or not p or n==p:return ()
        work=[(n,)];seen={n}
        for row in work:
            for v in sorted(self.parents.get(row[-1],())):
                if v==p:return (*row,v)
                if v not in seen:seen.add(v);work.append((*row,v))
        return ()
    def describe(self,text,subject):
        n=self.known(subject)
        if n is None:return ()
        return tuple((d,obs) for d,c in self.concepts.get(n,()) if (obs:=witness(text,c)))
    def diagnostic(self,text,choices):
        ns={self.known(c) for c in choices}-{None}
        domains={d for n in ns for d,_ in self.concepts.get(n,())}
        if not domains:return ()
        data=prepare(text)
        if data is None:return ()
        out=[]
        for n,records in self.concepts.items():
            if n in self.ambiguous:continue
            for d,c in records:
                if d in domains and (obs:=witness(text,c,prepared=data)):
                    out.append((n,d,obs))
        return tuple(out)
    def date(self,s,r="year"):
        vs=self.values(s,r)
        if len(vs)!=1:return None
        m=re.fullmatch(r"([1-9][0-9]{0,3})(?: (bc|bce|ad|ce))?",vs[0])
        if not m:return None
        y=int(m[1]);return -y if m[2] in ("bc","bce") else y

@lru_cache(maxsize=1)
def kb():
    # Late import prevents a cycle when the independent domain modules load.
    from mmlu_r30_graphs import GRAPHS_R30
    return Knowledge((*GRAPHS,*NEW_GRAPHS,*GRAPHS_R30))
