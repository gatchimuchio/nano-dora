# SPDX-License-Identifier: Apache-2.0
"""Cross-domain typed graph composition with explicit alias identity."""
from collections import defaultdict
import re
from mmlu_model_support import clean
from mmlu_semantic_features import equivalent,witness,prepare

def term(s):
    return re.sub(r"^(?:a|an|the)\s+","",clean(s)).replace("'","").strip(" :;,")

class Ontology:
    def __init__(self,graphs):
        self.graphs=tuple(graphs)
        self.nodes=defaultdict(list)
        self.aliases=defaultdict(set)
        for g in self.graphs:
            for c in g.items:
                n=term(c.name)
                self.nodes[n].append((g.domain,c))
                for a in (n,*c.aliases):self.aliases[term(a)].add(n)
        # Same spelling need not mean the same entity across domains.
        self.ambiguous={n for n,rs in self.nodes.items() if len(rs)>1}
        self.edges=defaultdict(set)
        self.parents=defaultdict(set)
        for n,records in self.nodes.items():
            if n in self.ambiguous:continue
            # Ambiguous aliases never become edges.
            for _,c in records:
                for r,o in c.relations:
                    v=self.resolve(o)
                    if v is not None:self.edges[n,r].add(v)
                for parent in c.parents:
                    v=self.resolve(parent)
                    if v is not None and v!=n:self.parents[n].add(v)
        self._inverse=defaultdict(set)
        for (n,r),values in self.edges.items():
            for v in values:self._inverse[r,v].add(n)

    def resolve(self,text):
        s=term(text);a=self.aliases.get(s)
        if a:
            n=next(iter(a)) if len(a)==1 else None
            return n if n not in self.ambiguous else None
        return s

    def known(self,text):
        n=self.resolve(text)
        return n if n in self.nodes else None

    def values(self,n,r):
        return tuple(sorted(self.edges.get((n,r),())))

    def inverse(self,r,v):
        return tuple(sorted(self._inverse.get((r,v),())))

    def ancestor_path(self,n,target):
        if n is None or n==target:return ()
        paths=[(n,)];seen={n}
        while paths:
            path=paths.pop(0)
            for parent in sorted(self.parents.get(path[-1],())):
                if parent==target:return (*path,parent)
                if parent not in seen:seen.add(parent);paths.append((*path,parent))
        return ()

    def describes(self,text,n,*,full=True):
        hits=[]
        for domain,c in self.nodes.get(n,()):
            if full:obs=witness(text,c)
            else:
                obs=tuple(sorted({p for g in c.criteria for p in g if equivalent(text,p)}))
            if obs:hits.append((domain,obs))
        return tuple(sorted(hits))

    def diagnostic(self,text,choices):
        ns={self.known(c) for c in choices}-{None}
        if not ns:return ()
        domains={d for n in ns for d,_ in self.nodes[n]}
        prepared=prepare(text)
        if prepared is None:return ()
        matches=[]
        for n,records in self.nodes.items():
            if n in self.ambiguous:continue
            for d,c in records:
                if d not in domains:continue
                obs=witness(text,c,prepared=prepared)
                if obs:matches.append((n,d,obs))
        return tuple(sorted(matches))

    def value_equal(self,text,node):
        n=self.resolve(text)
        if n is not None and n==node:return True
        if n is None or n in self.nodes or node in self.nodes:return False
        text=re.sub(r"^(?:to|by|through)\s+","",term(text))
        return equivalent(text,node)
