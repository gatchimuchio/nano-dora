# SPDX-License-Identifier: Apache-2.0
"""Context-bound premise and consequence reasoning.

The input's declarative prefix is a local premise scope, not a fact about
the world. A final question is separately compiled into the existing
typed relation and truth contracts. Complete conditional assertions may
license forward inference; lexical similarity, converse and absence may
not. All proof steps retain their input/source spans.
"""
from dataclasses import dataclass
import re

from . import fact_graph as facts, role_frames as frames
from . import semantic_memory as semantics, statement_reasoning as statements
from .predicate_memory import PredicateGraph, parse_auxiliary
from .reasoning_memory import unscoped

_SPLIT=re.compile(r"(?<=[.!?])\s+")
_PREFIX=re.compile(r"^(?:assume|suppose|given) that\s+",re.I)
_TASK_PREFIX=re.compile(r"^(?:based on (?:the|these) (?:above )?(?:premises|facts|information|observations)|given (?:the|these) (?:above )?(?:premises|facts|information|observations)|therefore|from (?:the|these) (?:above )?(?:premises|facts|information|observations)),\s+",re.I)
_CONCLUSION=re.compile(r"^(?:which|what)(?: of (?:the following|these))?(?: (?:statements?|conclusions?|claims?|assertions?))? (?:logically )?follows?(?: from (?:the|these) (?:above )?(?:premises|facts|information|observations))?$",re.I)
_CLASS=re.compile(r"^(?:what|which)(?: type| kind| class| category) of [\w -]+? (?:is|are) (.+)$",re.I)
_RULE=re.compile(r"^if (.+?)(?:,\s*then\s+|,\s+|\s+then\s+)(.+)$",re.I)
_SOURCE_BLOCK=re.compile(r'["“”«»]|\b(?:fictional|hypothetical|suppose|imagine|example scenario)\b',re.I)
_LOCAL_BLOCK=re.compile(r'["“”«»]|\b(?:fictional|hypothetical|suppose|imagine|example scenario|according to|reported|claimed|believed|allegedly)\b',re.I)


@dataclass(frozen=True)
class Rule:
    premises:tuple
    conclusion:semantics.Clause
    source:str
    span:str


@dataclass(frozen=True)
class Observations:
    clauses:tuple=()
    universals:tuple=()
    relations:tuple=()
    roles:tuple=()
    alternatives:tuple=()
    rules:tuple=()


@dataclass(frozen=True)
class Request:
    local:Observations
    kind:str
    target:object
    query:str|None


def _rule(source,text):
    m=_RULE.fullmatch(text.strip().rstrip("."))
    if not m:
        return None
    lhs=statements.expression(m[1])
    rhs=statements.expression(m[2])
    if (not lhs or lhs.operator not in {"atom","and"} or not rhs
            or rhs.operator!="atom" or rhs.atoms[0] in lhs.atoms):
        return None
    return Rule(lhs.atoms,rhs.atoms[0],source,text.strip())


def _rows(source,text):
    clauses=semantics.parse_text(source,text)
    nominal,universals=parse_auxiliary(source,text)
    more,alternatives=statements._source_statements(source,text)
    rules=tuple(r for s in _SPLIT.split(text.strip()) if (r:=_rule(source,s)))
    return Observations(tuple(dict.fromkeys((*clauses,*nominal,*more))),universals,
                        tuple(facts.parse_facts(source,text)),frames.parse_source(source,text),
                        alternatives,rules)


def _merge(rows):
    return Observations(*(tuple(dict.fromkeys(v for row in rows for v in getattr(row,key)))
                          for key in Observations.__dataclass_fields__))


def _parse_local(question):
    if not 1<=len(question)<=4000 or not question.rstrip().endswith("?"):
        return None
    s=_SPLIT.split(question.strip())
    if not 2<=len(s)<=17 or any(not x.endswith(".") for x in s[:-1]):
        return None
    target=_TASK_PREFIX.sub("",s[-1]).strip()
    parts=[]
    for i,span in enumerate(s[:-1]):
        # The explicit introductory assumption marker applies only to
        # the local premise. Do not erase other context/qualifiers.
        raw=_PREFIX.sub("",span) if i==0 else span
        if _LOCAL_BLOCK.search(raw) or len(raw)>900 or not raw.strip():
            return None
        # Every premise must be interpreted; silently dropping a clause
        # could discard an exception or conflicting observation.
        row=_rows("input-premise:"+str(i+1),raw)
        if not any(getattr(row,k) for k in Observations.__dataclass_fields__):
            return None
        parts.append(row)
    return _merge(parts),target


def request(question,choices):
    parsed=_parse_local(question)
    if not parsed:
        return None
    local,target=parsed
    tail=target.rstrip("?").strip()
    if match:=_CLASS.fullmatch(tail):
        obj=facts._norm(match[1])
        if not facts._atom(obj) or not all(facts._atom(facts._norm(c)) for c in choices):
            return None
        ps=tuple(facts.Proposition(obj,"member",facts._class(c)) for c in choices)
        if len(set(ps))==len(ps):
            # This request concerns class membership, not the words
            # included in the candidate list.
            return Request(local,"facts",ps,obj+" classification")
        return None
    ps=tuple(facts.proposition(target,c) for c in choices)
    if all(ps) and len(set(ps))==len(ps):
        return Request(local,"facts",ps,facts.graph_query(ps))
    if req:=statements.request(target,choices):
        return Request(local,"truth",req,req.query)
    if _CONCLUSION.fullmatch(tail):
        es=tuple(statements.expression(c) for c in choices)
        if all(es) and len(set(es))==len(es):
            return Request(local,"truth",statements.TruthRequest(es,(True,)*len(es),None),None)
        return None
    if req:=frames.request(target,choices):
        return Request(local,"role",req,req.query)
    hs=semantics.hypotheses(target,choices)
    if hs and len(set(hs))==len(hs):
        return Request(local,"semantic",hs,semantics.semantic_query(hs))
    return None


def _origins(witnesses):
    return tuple(dict.fromkeys((w.source,w.span) for w in witnesses))


def _close(row):
    """Bound finite forward closure over complete named propositions.

    Recheck every fired premise against the final graph. If information
    later contradicts a premise, the entire attempted derivation is
    invalidated rather than treating a contradiction as positive proof.
    """
    known=list(row.clauses)
    # Keep one derived trace per grounded conclusion, but all direct
    # conflicting observations. Duplicate derivations cannot inflate weight.
    derived=set()
    fired=[]
    if len(row.rules)>96:
        return None
    for _ in range(12):
        graph=PredicateGraph(known,row.universals,row.relations)
        additions=[]
        for r in row.rules:
            if r in fired:
                continue
            pairs=tuple(graph.prove(p) for p in r.premises)
            if any(p.supported and p.contradicted for p in pairs):
                return None
            if not all(p.supported for p in pairs):
                continue
            fired.append(r)
            if r.conclusion in derived:
                continue
            derived.add(r.conclusion)
            trace=tuple(dict.fromkeys((w.source,w.span) for p in pairs for w in p.supported))
            span=r.span+" | premises: "+"; ".join(f"{src}: {text}" for src,text in trace)
            if len(span)>16000:
                return None
            additions.append(semantics.Witness(r.conclusion,r.source,span))
        if not additions:
            final=PredicateGraph(known,row.universals,row.relations)
            for r in fired:
                if any(not p.supported or p.contradicted for p in (final.prove(p) for p in r.premises)):
                    return None
            return tuple(known)
        known.extend(additions)
        if len(derived)>128:
            return None
    return None


def _unique(proofs):
    if any(p.supported and p.contradicted for p in proofs):
        return None
    chosen=tuple((i,_origins(p.supported)) for i,p in enumerate(proofs) if p.supported)
    return chosen[0] if len(chosen)==1 else None


def select(req,records=()):
    row=_merge((req.local,*records))
    if req.kind=="facts":
        graph=facts.FactGraph(row.relations)
        return _unique(tuple(graph.prove(p) for p in req.target))
    if req.kind=="role":
        chosen=frames.FrameGraph(row.roles).select(req.target)
        return (chosen[0],_origins(chosen[1])) if chosen else None
    known=_close(row)
    if known is None:
        return None
    if req.kind=="truth":
        return statements.TruthGraph(known,row.universals,row.relations,row.alternatives).select(req.target)
    graph=PredicateGraph(known,row.universals,row.relations)
    return _unique(tuple(graph.prove(p) for p in req.target))


class 文脈前提作用:
    名称="参照関係寄与:文脈前提証明"

    def __init__(self,question,choices,records,session):
        self.question=question
        self.choices=tuple(choices)
        self.request=request(question,self.choices)
        self.records={r.識別子:r for r in records}
        self.session=session
        self.rows={}
        self.results={}

    @property
    def applicable(self):
        return self.request is not None

    def _select(self,keys):
        key=frozenset(keys)
        if key not in self.results:
            self.results[key]=select(self.request,tuple(self.rows[k] for k in sorted(key)))
        return self.results[key]

    def 評価群(self,context,candidates):
        from minidora.模型 import 関係寄与
        if not self.applicable or context.現在.表層!=self.question:
            return {}
        refs=dict(self.records)
        if self.session:
            refs.update(self.session.records_by_id)
        for k,r in refs.items():
            if k not in self.rows:
                self.rows[k]=(_rows(k,r.内容) if unscoped(r) and len(r.内容)<=120000
                              and not _SOURCE_BLOCK.search(r.内容) else Observations())
                self.results.clear()
        full=self._select(refs)
        if full is None:
            return {}
        active={r.識別子 for r in context.参照状態 if r.証拠利用可}&set(refs)
        local=self._select(active)
        if local is None or local[0]!=full[0]:
            return {}
        i,witnesses=local
        trace=(f"premise-scope: {self.request.kind}",*(f"{source}: {span}" for source,span in witnesses))
        return {cid:関係寄与(self.名称,1,trace) for cid,c in candidates
                if c.証拠利用可 and c.表層==self.choices[i]}
