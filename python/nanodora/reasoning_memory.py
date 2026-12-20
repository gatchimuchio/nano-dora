# SPDX-License-Identifier: Apache-2.0
"""Per-judgment working memory: observation, derivation, missing premise.

Nothing stored here is an answer or durable benchmark state. A new source
invalidates cached proofs. A missing edge is a retrieval request, not a fact.
"""
from collections import Counter, deque
from .fact_graph import FactGraph, Proposition, parse_facts


def unscoped(record):
    return record is not None and not (record.時点 or record.範囲 or any(
        k not in {"wikipedia_detail", "publication_date"} and not k.startswith("hds_")
        for k,_ in record.条件))


class 能力作業記憶:
    """Bounded, append-only derivation journal for one module and judgment.

    A step is immutable and may depend only on earlier steps in this
    namespace. No row identity, scoring data or cross-question storage.
    """
    def __init__(self, metrics):
        self._steps={}
        self._metrics=metrics

    def 導出(self, name, inputs, calculate, *, 依存=()):
        if (not isinstance(name,str) or not name.strip() or len(name)>128
                or not isinstance(inputs,tuple) or not all(isinstance(x,str) for x in inputs)
                or not isinstance(依存,tuple) or any(x not in self._steps for x in 依存)):
            raise ValueError("invalid derivation identity, input or dependency")
        if name in self._steps:
            old_inputs, old_deps, result=self._steps[name]
            if (old_inputs,old_deps)!=(inputs,依存):
                raise ValueError("derivation identity conflict")
            self._metrics["module_step_reuse"]+=1
            return result
        if len(self._steps)>=128:
            raise ValueError("module step budget exhausted")
        result=calculate()
        if not isinstance(result,tuple) or any(not isinstance(x,str) for x in result):
            raise TypeError("module step must be an immutable string tuple")
        self._steps[name]=(inputs,依存,result)
        self._metrics["module_steps"]+=1
        return result

    def 参照(self,name):
        result=self._steps[name][2]
        self._metrics["module_step_reuse"]+=1
        return result

    def 履歴(self):
        return tuple((name,*step) for name,step in self._steps.items())


class 推論作業記憶:
    def __init__(self, hypotheses=()):
        self.hypotheses = tuple(p for p in hypotheses if p is not None)
        self.records = {}
        self.facts = {}
        self._semantic = {}
        self._definitions = {}
        self._predicate_auxiliary = {}
        self.semantic_hypotheses = ()
        self._predicate_asked = set()
        self._modules = {}
        self._module_memory = {}
        self.revision = 0
        self._graphs = {}
        self._proofs = {}
        self._asked = set()
        self.metrics = Counter()

    def observe(self, records):
        for record in records:
            key = record.識別子
            if key in self.records:
                if self.records[key] != record:
                    raise ValueError("working memory identity conflict")
                continue
            self.records[key] = record
            self.facts[key] = tuple(parse_facts(key,record.内容)) if unscoped(record) else ()
            self.revision += 1
            self._graphs.clear()
            self._proofs.clear()
            self.metrics["observations"] += 1

    def graph(self, allowed=None):
        key = None if allowed is None else frozenset(allowed).intersection(self.facts)
        if key not in self._graphs:
            self._graphs[key] = FactGraph(f for k,fs in self.facts.items()
                                         if key is None or k in key for f in fs)
        return self._graphs[key]

    def prove(self, p, allowed=None):
        scope = None if allowed is None else frozenset(allowed).intersection(self.facts)
        key = (p,scope)
        if key in self._proofs:
            self.metrics["proof_reuse"] += 1
        else:
            self._proofs[key] = self.graph(scope).prove(p)
            self.metrics["proof_evaluations"] += 1
        return self._proofs[key]

    def missing_query(self):
        """Bounded forward chaining; use grounded intermediate entities only."""
        graph = self.graph()
        for p in self.hypotheses:
            if p.relation not in {"member","subclass","inside","greater than"}:
                continue
            proof = self.prove(p)
            if proof.supported or proof.contradicted:
                continue
            walk = deque([(p.subject, p.relation, 0)])
            visited = {p.subject}
            while walk and len(visited) <= 128:
                current, relation, depth = walk.popleft()
                if depth >= 5:
                    continue
                for f in graph.out.get((current,relation),()):
                    if not f.positive or f.object in visited or graph.index.get((current,relation,f.object,False)):
                        continue
                    next_relation = "subclass" if p.relation == "member" else p.relation
                    visited.add(f.object)
                    walk.append((f.object,next_relation,depth+1))
                    if f.object == p.object:
                        continue
                    query = " ".join((f.object,p.object,{"subclass":"classification","inside":"location","greater than":"comparison"}[next_relation]))
                    if query in self._asked or len(query)>240:
                        continue
                    self._asked.add(query)
                    self.metrics["missing_premise_requests"] += 1
                    return query
        return None

    def definitions(self,key):
        from .definition_memory import parse_definitions
        if key not in self._definitions:
            r=self.records[key]
            self._definitions[key]=parse_definitions(key,r.内容) if unscoped(r) else ()
            self.metrics["definition_parses"]+=1
        else:
            self.metrics["definition_reuse"]+=1
        return self._definitions[key]

    def semantic(self,key):
        from .semantic_memory import parse_text
        if key not in self._semantic:
            r=self.records[key]
            self._semantic[key]=parse_text(key,r.内容) if unscoped(r) else ()
            self.metrics["semantic_parses"]+=1
        else:
            self.metrics["semantic_reuse"]+=1
        return self._semantic[key]

    def predicate_auxiliary(self,key):
        from .predicate_memory import parse_auxiliary
        if key not in self._predicate_auxiliary:
            r=self.records[key]
            self._predicate_auxiliary[key]=parse_auxiliary(key,r.内容) if unscoped(r) else ((),())
            self.metrics["predicate_parses"]+=1
        else:
            self.metrics["predicate_reuse"]+=1
        return self._predicate_auxiliary[key]

    def missing_predicate_query(self):
        from .predicate_memory import missing_queries
        for q in missing_queries(self.semantic_hypotheses,self.records,self):
            if q not in self._predicate_asked and len(self._predicate_asked)<16:
                self._predicate_asked.add(q)
                self.metrics["predicate_missing_premise_requests"]+=1
                return q
        return None

    def module_memory(self,key):
        if key not in self._module_memory:
            self._module_memory[key]=能力作業記憶(self.metrics)
        return self._module_memory[key]

    def module_observations(self,key,observe):
        from .module_contract import 命題観測
        if key not in self._modules:
            values=observe()
            if not isinstance(values,tuple) or any(not isinstance(v,命題観測) for v in values):
                raise TypeError("invalid module observation contract")
            self._modules[key]=values
            self.metrics["module_evaluations"]+=1
        else:
            self.metrics["module_reuse"]+=1
        return self._modules[key]

    def snapshot(self):
        return {"sources":len(self.records), "facts":sum(map(len,self.facts.values())),
                "revision":self.revision, "semantic_clauses":sum(map(len,self._semantic.values())), "module_observations":sum(map(len,self._modules.values())), **dict(self.metrics)}
