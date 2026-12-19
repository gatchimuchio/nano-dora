# SPDX-License-Identifier: Apache-2.0
"""Source-bound predicate inheritance and explicit nominal relations.

Only explicit universal assertions license inheritance. A relation on an
individual is not a rule about the class. Derivations retain every original
witness and stop at a contradicted membership/rule. No stored world facts.
"""
from collections import defaultdict
from dataclasses import dataclass
import re

from .fact_graph import FactGraph, Proposition, _class
from .semantic_memory import Clause, Witness, _noun, _norm, _BLOCK, _QUOTE, parse_clause

_ROLE = r"function|purpose|role|cause|effect|result|location|origin|definition|meaning"
_NOMINAL = re.compile(r"^(?:the|a|an) ("+_ROLE+r") of (.+?) (is|was) (not\s+)?(.+)$",re.I)
_INVERSE = re.compile(r"^(.+?) (is|was) (not\s+)?(?:the|a|an) ("+_ROLE+r") of (.+)$",re.I)
_Q_VALUE = re.compile(r"^(?:what|which(?: of the following)?) (?:is|was) (?:the|a|an) ("+_ROLE+r") of (.+)$",re.I)
_Q_CHOICE = re.compile(r"^(?:which(?: of (?:the following|these))?|what) (?:is|was) (?:a|an|the) ("+_ROLE+r") of (.+)$",re.I)
_UNIVERSAL = re.compile(r"^(?:all|every|each)\s+(.+)$",re.I)
_NEGATIVE = re.compile(r"^(?:no)\s+(.+)$",re.I)
_SCOPE = re.compile(r"\b(?:and|or|either|neither|some|most|few|many|only|except|not all|not necessarily|"
                    r"if|unless|when|while|may|might|could|would|should|usually|sometimes|"
                    r"formerly|previously|according to|hypothetical|example|suppose|imagine)\b",re.I)

def _nominal(raw):
    m=_NOMINAL.fullmatch(raw.strip().rstrip("."))
    if _BLOCK.search(raw) or _QUOTE.search(raw): return None
    if m:
        role,subject,tense,negative,value=m.groups()
    elif inverse:=_INVERSE.fullmatch(raw.strip().rstrip(".")):
        value,tense,negative,role,subject=inverse.groups()
    else:
        return None
    s,v=_noun(subject),_noun(value)
    if not s or not v:return None
    return Clause(s,"nominal:"+role.casefold(),v,"past" if tense.lower()=="was" else "present",not bool(negative))

def nominal_question(question,choices):
    q=question.strip().rstrip("?").strip()
    if len(q)>350 or _BLOCK.search(q) or _QUOTE.search(q):return ()
    # Copula, grammatical articles and role words do not determine an answer.
    m=_Q_VALUE.fullmatch(q) or _Q_CHOICE.fullmatch(q)
    if not m:return ()
    role,subject=m.groups(); s=_noun(subject)
    if not s:return ()
    tense="past" if re.search(r"\bwas\b",q,re.I) else "present"
    ps=tuple(Clause(s,"nominal:"+role.casefold(),_noun(c),tense) for c in choices)
    return ps if all(p.object for p in ps) else ()

@dataclass(frozen=True)
class Universal:
    cls:str
    predicate:str
    object:str
    tense:str
    positive:bool
    source:str
    span:str

def parse_auxiliary(source,text):
    if len(text)>120000 or _QUOTE.search(text) or re.search(r"\b(?:fictional|hypothetical|suppose|imagine|example scenario)\b",text,re.I):
        return (),()
    nominal=[]; rules=[]
    for raw in re.split(r"(?<=[.!?])\s+|[\r\n]+",text.strip()):
        if not raw or len(raw)>350 or raw.endswith(("?","!")) or _SCOPE.search(raw):continue
        if c:=_nominal(raw):
            nominal.append(Witness(c,source,raw.strip()))
            continue
        m=_UNIVERSAL.fullmatch(raw) or _NEGATIVE.fullmatch(raw)
        if not m:continue
        c=parse_clause(m[1])
        if not c or c.predicate in {"be","do"} or c.tense!="present" or (_NEGATIVE.fullmatch(raw) and not c.positive):continue
        # Restrict quantified classes to simple class names. FactGraph
        # preserves different individual/class namespaces and memberships.
        if not re.fullmatch(r"[\w][\w -]{0,80}",c.subject) or re.search(r"\b(?:of|by|in|from|to|with|for)\b",c.subject):continue
        cls=_class(c.subject)
        if not cls:continue
        rules.append(Universal(cls,c.predicate,c.object,c.tense,c.positive and not bool(_NEGATIVE.fullmatch(raw)),source,raw.strip()))
    return tuple(nominal),tuple(rules)

@dataclass(frozen=True)
class PredicateProof:
    supported:tuple=()
    contradicted:tuple=()

class PredicateGraph:
    def __init__(self,clauses,rules,facts):
        self.direct=defaultdict(list);self.rules=defaultdict(list)
        for w in clauses:self.direct[w.clause].append(w)
        for r in rules:self.rules[(r.predicate,r.object,r.tense)].append(r)
        self.taxonomy=FactGraph(facts)

    def prove(self,p):
        pos=list(self.direct.get(p,()));neg=list(self.direct.get(p.complement(),()))
        # Only universal present-tense predicates are inherited.
        if re.fullmatch(r"[A-Z0-9-]+",p.subject):
            return PredicateProof(tuple(pos),tuple(neg))
        for rule in self.rules.get((p.predicate,p.object,p.tense),()):
            # A contradictory classification cannot license inference.
            proof=self.taxonomy.prove(Proposition(_norm(p.subject).casefold(),"member",rule.cls))
            if not proof.supported or proof.contradicted:continue
            path=(*proof.supported,rule)
            if rule.positive==p.positive:pos.extend(path)
            else:neg.extend(path)
        return PredicateProof(tuple(dict.fromkeys(pos)),tuple(dict.fromkeys(neg)))


def missing_queries(hypotheses, records, memory):
    """Request missing premises from observed classes, never assume them."""
    if not hypotheses or len(hypotheses)>26:
        return ()
    rows=[memory.predicate_auxiliary(k) for k in records]
    facts=tuple(f for k in records for f in memory.facts.get(k,()))
    rules=tuple(rule for _,rs in rows for rule in rs)
    taxonomy=FactGraph(facts)
    out=[]
    for p in sorted(set(hypotheses)):
        if p.tense!="present" or p.predicate.startswith("nominal:") or not p.positive:
            continue
        for r in rules:
            if (r.predicate,r.object,r.tense)!=(p.predicate,p.object,p.tense) or not r.positive:
                continue
            proof=taxonomy.prove(Proposition(p.subject.casefold(),"member",r.cls))
            if not proof.supported and not proof.contradicted:
                out.append(f"{p.subject} {r.cls} classification")
        for f in taxonomy.out.get((p.subject.casefold(),"member"),()):
            if not f.positive or taxonomy.index.get((f.subject,f.relation,f.object,False)):
                continue
            if not any(r.cls==f.object and (r.predicate,r.object)==(p.predicate,p.object) for r in rules):
                out.append(f"{f.object} {p.predicate} {p.object}")
    return tuple(dict.fromkeys(q for q in out if len(q)<=240))
