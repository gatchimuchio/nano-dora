# SPDX-License-Identifier: Apache-2.0
"""R46 independent positive knowledge reader, with R44/R45 competition.

No similarity scoring, negative inference, benchmark materials, or external
lookup. New evidence must involve a new R46 identity or category edge.
"""
from collections import defaultdict
from functools import lru_cache
import json
import re
import mmlu_r44k_relationships as base
from mmlu_r45k_relationships import graph as r45_graph
from mmlu_r46k_catalog import parse_new, PARENTS

class Graph(base.Graph):
    def __init__(self):
        prior=r45_graph()
        new=parse_new()
        super().__init__(records=(*prior.records,*new))
        self.new_ids=frozenset(r.ident for r in new)
        # Preserve old edges and compete with every prior concept.
        for c,ps in prior.parents.items():
            self.parents[c].update(ps)
        declared=frozenset((self.identity(c),self.identity(p)) for c,p in PARENTS.items())
        if any(c==p for c,p in declared):
            raise ValueError("self parent")
        self.new_edges=frozenset((c,p) for c,p in declared if p not in self.parents.get(c,()))
        for c,p in self.new_edges:
            self.parents[c].add(p)
        if any(self._cyclic(c,frozenset()) for c in self.parents):
            raise ValueError("cyclic category graph")
        self.first_token=defaultdict(set)
        self.atom_ids=frozenset(prior.atom_names)
        for r in self.records:
            # Avoid case-folded chemical symbols as prose definition tokens.
            if r.ident in self.atom_ids: continue
            for phrase in r.features[0]:
                self.first_token[base.tokens(phrase)[0]].add(r.ident)

    @lru_cache(maxsize=4096)
    def diagnose(self, description):
        candidates=set()
        for t in base.tokens(description):
            candidates.update(self.first_token.get(t,()))
        result=[]
        for ident in sorted(candidates):
            if w:=self.witness(self.by[ident],description):
                result.append((ident,w))
        return tuple(result)

    def pack(self,i,rule,ident,choices,**detail):
        if i is None: return None
        path=detail.get("path",())
        added=[(a,b) for a,b in zip(path,path[1:]) if (a,b) in self.new_edges]
        r=self.by[ident]
        new=ident in self.new_ids or bool(added)
        trace={"subject":ident,"domain":r.domain,"source_reference":r.source_url,
               "audit_status":"reference-linked; per-row review not represented",
               "witness":detail,"rule":rule}
        if added:
            trace["r46_category_edges"]=added
            trace["category_edge_audit"]="authored, unverified taxonomy links"
        # Keep prior proofs visible to competing solvers, but never return
        # them as new evidence from this registry adapter.
        prefix="r46_knowledge_" if new else "prior_knowledge_"
        return i,prefix+rule,json.dumps(trace,ensure_ascii=False,sort_keys=True,separators=(",",":")),base.key(choices[i])

@lru_cache(maxsize=1)
def graph():
    return Graph()

def _raw(question,choices):
    if (not isinstance(question,str) or not 1 <= len(question) <= base.MAX_TEXT
        or not isinstance(choices,(list,tuple)) or not 2 <= len(choices) <= base.MAX_CHOICES
        or not all(isinstance(x,str) and 1 <= len(x) <= base.MAX_TEXT for x in choices)):
        return None
    q=base.norm(question).strip(" ?!.:")
    if not q or len({base.key(x) for x in choices})!=len(choices):
        return None
    g=graph()
    # Complete literal clauses support recorded contrast/negation inside the
    # witness, but not negation or hypothetical modification of query direction.
    solvers=(base._conjoined,base._forward,base._reverse,base._definition)
    if not base.POLARITY.search(re.sub(r"\bfalse (?:positives?|negatives?)\b","",q)):
        solvers=(*solvers,base._category,base._statement)
    results=[p for solve in solvers if (p:=solve(g,q,choices))]
    if not results or len({p[0] for p in results})!=1:
        return None
    return next((p for p in results if p[1].startswith("r46_knowledge_")),None)

def infer(question,choices,*,numeric_only=False):
    if numeric_only: return None
    try:
        a=_raw(question,choices)
        if a is None: return None
        b=_raw(question,tuple(reversed(choices)))
        return a if b==(len(choices)-1-a[0],*a[1:]) else None
    except (ValueError,TypeError,IndexError,KeyError,RecursionError,re.error):
        return None
