# SPDX-License-Identifier: Apache-2.0
"""Source-bound truth of simultaneous and alternative propositions.

A compound candidate is a logical expression, not a token collection.
All atom identities, polarity, direction and original witnesses survive.
An unsupported atom is unknown; a false compound needs a refutation.
Only explicit, fully scoped clauses enter the inference graph. No stored
domain facts, candidate-index policies, or benchmark identities.
"""
from collections import defaultdict
from dataclasses import dataclass
import re

from .semantic_memory import Clause, Witness, _noun, _verb, parse_clause, parse_text
from .predicate_memory import PredicateGraph, parse_auxiliary
from .fact_graph import parse_facts
from .reasoning_memory import unscoped

_SUBJECT_HEAD=r"(?:which|what)(?: of (?:the following|these))?"
_STATEMENTS=r"(?:statements?|claims?|assertions?|options?|descriptions?)"
_RELATION=r"(?:about|regarding|concerning|of|with respect to)"
_TRUTH=r"(?:true|correct|accurate|supported|false|incorrect|inaccurate|not true|not correct|not accurate)"
_TOPICAL_FIRST=re.compile(
    rf"^{_SUBJECT_HEAD}(?: {_STATEMENTS})? {_RELATION} (.+?) (?:is|are) ({_TRUTH})$",re.I)
_TRUTH_FIRST=re.compile(
    rf"^{_SUBJECT_HEAD}(?: {_STATEMENTS})? (?:is|are) ({_TRUTH})(?: {_RELATION} (.+))?$",re.I)
_EXCEPTION=re.compile(
    rf"^all (?:of )?(?:the following|these)(?: {_STATEMENTS})?(?: {_RELATION} (.+?))? (?:is|are) (?:true|correct|accurate) (?:except|except for)$",re.I)
_EXPLICIT_BOOLEAN=re.compile(
    r"^(?:is it (?:true|correct) that|is the following (?:statement|claim|assertion) (?:true|correct)[: ]+|(?:true or false|true/false)[: ]+) (.+)$",re.I)
_AUX_BOOLEAN=re.compile(r"^(does|do|did)\s+(.+)$",re.I)
_COPULA_BOOLEAN=re.compile(r"^(is|are|was|were)\s+(.+)$",re.I)
_FALSE=re.compile(r"^(?:false|incorrect|inaccurate|not )",re.I)
_QUANTIFIER_OR_SCOPE=re.compile(
    r"\b(?:if|unless|assuming|suppose|imagine|hypothetical|fictional|example|"
    r"according to|usually|sometimes|may|might|would|should|except|"
    r"but|however|neither|either|because|although|whereas|in case|rather than|instead of)\b",re.I)
_QUOTE=re.compile(r'["“”«»]')
# A finite adjective inventory is grammatical (not a factual inventory).
# An unqualified long copular question is otherwise ambiguous: never choose
# a subject/object boundary merely because one interpretation has a witness.
_ADJECTIVES=frozenset("active inactive complete incomplete valid invalid available unavailable "
                      "enabled disabled approved rejected open closed empty occupied present absent "
                      "connected disconnected visible hidden positive negative equal unequal "
                      "correct incorrect true false required optional ready finished operational "
                      "stable unstable compatible incompatible independent dependent symmetric asymmetric "
                      "linear nonlinear continuous discrete".split())


@dataclass(frozen=True,order=True)
class Expression:
    operator:str
    atoms:tuple[Clause,...]


@dataclass(frozen=True)
class TruthRequest:
    expressions:tuple[Expression,...]
    expected:tuple[bool,...]
    query:str|None


@dataclass(frozen=True)
class TruthProof:
    positive:tuple=()
    negative:tuple=()
    conflict:bool=False


def _single(text,topic=None):
    raw=text.strip()
    if not raw or len(raw)>350:
        return None
    # A topic-bound predicate fragment may omit only its explicit subject.
    # Never replace another subject, invent a copula, or bind a free pronoun.
    if topic and re.match(r"^(?:is|are|was|were|has|have|had|does|do|did)\b",raw,re.I):
        p=parse_clause(topic+" "+raw)
        return p if p and p.subject==topic else None
    return parse_clause(raw)


def _related(atom,topic):
    if not topic:
        return True
    # Topic identity is an observed endpoint or an explicit possessive,
    # not a token overlap with a longer unrelated entity.
    return any(v==topic or v.startswith(topic+"'s ") or v.startswith(topic+"’s ")
               for v in (atom.subject,atom.object))


def expression(text,topic=None):
    raw=text.strip().rstrip(".")
    if (not raw or len(raw)>900 or _QUOTE.search(raw) or _QUANTIFIER_OR_SCOPE.search(raw)
            or re.search(r"[!?;:\n]",raw)):
        return None
    if p:=_single(raw,topic):
        return Expression("atom",(p,)) if _related(p,topic) else None
    connectors=re.findall(r"\b(and|or)\b",raw,re.I)
    if not connectors or len(connectors)>5 or len({x.casefold() for x in connectors})!=1:
        return None
    op=connectors[0].casefold()
    parts=re.split(r"\s+"+op+r"\s+",raw,flags=re.I)
    atoms=tuple(_single(p,topic) for p in parts)
    if not all(atoms) or not all(_related(p,topic) for p in atoms):
        return None
    # A noun-list, a conditional, or a mixed AND/OR precedence tree is not
    # silently fragmented. Duplicates are rejected instead of reweighted.
    if len(set(atoms))!=len(atoms):
        return None
    return Expression(op,tuple(sorted(atoms)))


def _boolean_expression(question):
    if m:=_EXPLICIT_BOOLEAN.fullmatch(question):
        return expression(m[1])
    if m:=_AUX_BOOLEAN.fullmatch(question):
        auxiliary,tail=m.groups()
        tokens=tail.split()
        possibilities=set()
        for i in range(1,len(tokens)-1):
            if not _verb(tokens[i]):
                continue
            p=parse_clause(" ".join(tokens[:i])+" "+auxiliary+" "+" ".join(tokens[i:]))
            if p:
                possibilities.add(p)
        return Expression("atom",(next(iter(possibilities)),)) if len(possibilities)==1 else None
    if m:=_COPULA_BOOLEAN.fullmatch(question):
        auxiliary,tail=m.groups()
        words=tail.split()
        splits=set()
        for i in range(1,len(words)):
            subject,obj=" ".join(words[:i])," ".join(words[i:])
            # Explicit predicate article or a recognized trailing adjective
            # binds a unique complement. Multiword adjective phrases are not
            # split by searching for a matching reference.
            if (words[i].casefold() in {"a","an","the"} or
                len(words)-i==1 and words[i].casefold() in _ADJECTIVES or
                len(words)-i==2 and words[i].casefold()=="not" and words[i+1].casefold() in _ADJECTIVES):
                p=parse_clause(subject+" "+auxiliary+" "+obj)
                if p:
                    splits.add(p)
        return Expression("atom",(next(iter(splits)),)) if len(splits)==1 else None
    return None


def request(question,choices):
    q=question.strip().rstrip("?").strip()
    if not q or len(q)>900 or _QUOTE.search(q) or len(choices)<2:
        return None
    # A yes/no answer is accepted only for a precisely bound proposition;
    # free-text rationales are additional claims and are not ignored.
    answer=tuple(c.strip().rstrip(".").casefold() for c in choices)
    if len(answer)==2 and set(answer) in ({"yes","no"},{"true","false"}):
        if _QUANTIFIER_OR_SCOPE.search(q):
            return None
        e=_boolean_expression(q)
        if e:
            anchors=tuple(dict.fromkeys(p.subject for p in e.atoms))
            query=" ".join(anchors)+" "+" ".join(dict.fromkeys(p.predicate for p in e.atoms))
            return TruthRequest((e,e),tuple(c in {"yes","true"} for c in answer),query[:240] if len(query)<=240 else None)
    if m:=_TOPICAL_FIRST.fullmatch(q):
        raw_topic,truth=m.groups()
    elif m:=_TRUTH_FIRST.fullmatch(q):
        truth,raw_topic=m.groups()
    elif m:=_EXCEPTION.fullmatch(q):
        raw_topic,truth=m[1],"false"
    else:
        return None
    topic=_noun(raw_topic) if raw_topic else None
    if raw_topic and not topic:
        return None
    xs=tuple(expression(c,topic) for c in choices)
    if not all(xs) or len(set(xs))!=len(xs):
        return None
    return TruthRequest(xs,tuple(not bool(_FALSE.search(truth)) for _ in xs),topic)


def _source_statements(source,text):
    # A quotation or an explicit fictional scope is not a source of free
    # facts. A bare disjunction is retained as a disjunction, not distributed.
    if (not isinstance(text,str) or len(text)>120000 or _QUOTE.search(text)
            or re.search(r"\b(?:fictional|hypothetical|suppose|imagine|example scenario)\b",text,re.I)):
        return (),()
    atoms=[]
    disjunctions=[]
    for raw in re.split(r"(?<=[.!?])\s+|[\r\n]+",text.strip()):
        if not raw or raw.endswith(("?","!")):
            continue
        e=expression(raw)
        if not e or e.operator=="atom":
            continue
        if e.operator=="and":
            atoms.extend(Witness(p,source,raw.strip()) for p in e.atoms)
        else:
            disjunctions.append((e,source,raw.strip()))
    return tuple(atoms),tuple(disjunctions)


class TruthGraph:
    def __init__(self,clauses,rules,facts,disjunctions=()):
        self.graph=PredicateGraph(clauses,rules,facts)
        self.disjunctions=defaultdict(list)
        for e,source,span in disjunctions:
            self.disjunctions[e].append((source,span))

    def prove(self,e):
        pairs=tuple(self.graph.prove(p) for p in e.atoms)
        if any(p.supported and p.contradicted for p in pairs):
            return TruthProof(conflict=True)
        def collect(parts):
            return tuple(dict.fromkeys((w.source,w.span) for group in parts for w in group))
        positive=tuple(p.supported for p in pairs)
        negative=tuple(p.contradicted for p in pairs)
        if e.operator in {"atom","and"}:
            yes=collect(positive) if all(positive) else ()
            no=collect(negative) if any(negative) else ()
        elif e.operator=="or":
            yes=tuple(dict.fromkeys((*collect(positive),*self.disjunctions.get(e,()))))
            no=collect(negative) if all(negative) else ()
        else:
            return TruthProof(conflict=True)
        return TruthProof(yes,no,bool(yes and no))

    def select(self,req):
        proofs=tuple(self.prove(e) for e in req.expressions)
        if any(p.conflict for p in proofs):
            return None
        supported=tuple((i,p.positive if truth else p.negative)
            for i,(p,truth) in enumerate(zip(proofs,req.expected))
            if (p.positive if truth else p.negative))
        return supported[0] if len(supported)==1 else None


class 命題選択作用:
    名称="参照関係寄与:複合命題証明"

    def __init__(self,question,choices,records,session,memory):
        self.question=question
        self.choices=tuple(choices)
        self.request=request(question,self.choices)
        self.records={r.識別子:r for r in records}
        self.session=session
        self.memory=memory
        self.rows={}
        self.graphs={}

    @property
    def applicable(self):
        return self.request is not None

    def _observe(self,key,r):
        if key in self.rows:
            return
        if not unscoped(r):
            self.rows[key]=((),(),(),())
        else:
            if key in self.memory.records:
                clauses=self.memory.semantic(key)
                nominal,rules=self.memory.predicate_auxiliary(key)
                facts=self.memory.facts[key]
            else:
                clauses=parse_text(key,r.内容)
                nominal,rules=parse_auxiliary(key,r.内容)
                facts=tuple(parse_facts(key,r.内容))
            additional,disjunctions=_source_statements(key,r.内容)
            self.rows[key]=(tuple(dict.fromkeys((*clauses,*nominal,*additional))),rules,facts,disjunctions)
        self.graphs.clear()

    def _graph(self,scope):
        signature=frozenset(scope)
        if signature not in self.graphs:
            rows=tuple(v for k,v in self.rows.items() if k in signature)
            self.graphs[signature]=TruthGraph(
                (x for row in rows for x in row[0]),(x for row in rows for x in row[1]),
                (x for row in rows for x in row[2]),(x for row in rows for x in row[3]))
        return self.graphs[signature]

    def 評価群(self,context,candidates):
        from minidora.模型 import 関係寄与
        if not self.applicable or context.現在.表層!=self.question:
            return {}
        refs=dict(self.records)
        if self.session:
            refs.update(self.session.records_by_id)
        for key,r in refs.items():
            self._observe(key,r)
        full=self._graph(refs).select(self.request)
        if full is None:
            return {}
        active={r.識別子 for r in context.参照状態 if r.証拠利用可}
        chosen=self._graph(active).select(self.request)
        if chosen is None or chosen[0]!=full[0]:
            return {}
        i,witnesses=chosen
        e=self.request.expressions[i]
        trace=(f"compound={e.operator}; required-truth={self.request.expected[i]}",
               *(f"{source}: {span}" for source,span in witnesses))
        return {cid:関係寄与(self.名称,1,trace) for cid,c in candidates
                if c.証拠利用可 and c.表層==self.choices[i]}
