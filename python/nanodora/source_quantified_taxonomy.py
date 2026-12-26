# SPDX-License-Identifier: Apache-2.0
"""Monadic quantified class inference over explicit independent source statements.

Universal and existential relations remain distinct. No existential import
from an 'all' statement, no conversion of 'all' to its converse, and no
conclusion from an inconsistent class/witness. Every derivation can be
recomputed from active original passages.
"""
from collections import defaultdict,deque
from dataclasses import dataclass
import re
from .evidence_frames import entity,norm,sentences,Witness

_BLOCK=re.compile(r"\b(?:usually|typically|generally|normally|often|sometimes|rarely|can|cannot|"
                  r"only|exactly|at least|at most|approximately|necessarily|possibly|"
                  r"including|such as|except|unless|many|most|few|other|certain|"
                  r"historically|formerly|currently|not necessarily)\b",re.I)
_IRREGULAR={"people":"person","children":"child","men":"man","women":"woman",
            "mice":"mouse","teeth":"tooth","feet":"foot","geese":"goose"}
_INVARIANT={"species","series","news","status","physics","economics","mathematics","ethics","glass","class","mass","bias","analysis","basis","crisis","synthesis","hypothesis","process","business","cross","access"}
def category(raw):
    s=entity(raw)
    if s is None or _BLOCK.search(s) or re.search(r"\d|[()&/]",s):return None
    # Number morphology of the last noun is allowed only in class context.
    # The irregular inventory is grammatical and contains no class facts.
    w=s.split();v=w[-1]
    if v in _IRREGULAR:v=_IRREGULAR[v]
    elif v not in _INVARIANT:
        if v.endswith("ies") and len(v)>4:v=v[:-3]+"y"
        elif v.endswith(("sses","shes","ches","xes","zzes")):v=v[:-2]
        elif len(v)>3 and v.endswith("s") and not v.endswith(("ss","us","is","ics")):v=v[:-1]
    w[-1]=v
    return " ".join(w)

@dataclass(frozen=True,order=True)
class Proposition:
    quantifier:str
    subject:str
    object:str
    def complement(self):
        return Proposition({"all":"some-not","no":"some","some":"no","some-not":"all"}[self.quantifier],self.subject,self.object)

@dataclass(frozen=True,order=True)
class Fact:
    subject:str
    relation:str
    object:str
    proposition:Proposition
    witness:Witness

@dataclass(frozen=True)
class Request:
    mode:str
    choices:tuple[Proposition,...]
    subjects:tuple[str,...]
    query:str

def proposition(raw,*,source=False):
    s=norm(raw).strip(" .?")
    if _BLOCK.search(s):return None
    q=a=b=None
    if m:=re.fullmatch(r"(all|every|each|no|some|not all) (.+?) (?:is|are) (not )?(.+)",s):
        q,a,b=m[1],m[2],m[4]
        if q=="not all":
            if m[3]:return None
            q="some-not"
        elif q in {"all","every","each"}:q="no" if m[3] else "all"
        elif q=="some":q="some-not" if m[3] else "some"
        elif q=="no" and m[3]:return None
    elif m:=re.fullmatch(r"(.+?) (?:is|are) (not )?(?:a |an )?(?:subclass|subtype|type|kind|category|class) of (.+)",s):
        if m[2]:return None # not a subtype is not disjointness
        q,a,b="all",m[1],m[3]
    elif source and (m:=re.fullmatch(r"([^:]+):\s*(?:a |an )?(?:subclass|subtype|type|kind|category|class) of (.+)",s)):
        q,a,b="all",m[1],m[2]
    if q is None:return None
    a,b=category(a),category(b)
    return Proposition(q,a,b) if a and b and a!=b else None

def parse(source,text):
    for s,span in sentences(text):
        p=proposition(s,source=True)
        if p:
            yield Fact(p.subject,"quantified-class",p.object,p,Witness(source,span))

def request(question,choices):
    q=norm(question).strip(" ?")
    m=re.fullmatch(r"(?:which|what)(?: of (?:the following|these))?(?: (?:statement|claim|conclusion|proposition|assertion))? (?:is|must be) (true|correct|false|incorrect|supported|necessarily true|necessarily false)(?: (?:about|regarding) (.+))?",q)
    if not m:return None
    ps=tuple(proposition(c) for c in choices)
    if len(ps)<2 or not all(ps) or len(set(ps))!=len(ps):return None
    topic=category(m[2]) if m[2] else None
    if m[2] and (not topic or any(topic not in (p.subject,p.object) for p in ps)):return None
    if m[1] in {"false","incorrect","necessarily false"}:ps=tuple(p.complement() for p in ps)
    subjects=tuple(sorted({x for p in ps for x in (p.subject,p.object)}))
    if len(subjects)>24:return None
    # Only a question-derived topic is exported as the ordinary query;
    # exact candidate-class lookup is confined to the fixed local corpus.
    return Request("quantified-class-entailment",ps,subjects,(topic or "classification")+" class relationships")

def _relevant(req,observations):
    rows=tuple(observations)
    if len(rows)>384:return None
    adj=defaultdict(set)
    for r in rows:
        adj[r.subject].add(r.object);adj[r.object].add(r.subject)
    names=set(req.subjects);pending=deque(names)
    while pending:
        a=pending.popleft()
        for b in adj[a]:
            if b not in names:names.add(b);pending.append(b)
        if len(names)>96:return None
    return tuple(r for r in rows if r.subject in names and r.object in names)

def _model(ps,check_nonempty_classes=False):
    """Satisfiability: existential witnesses need only their positive closure."""
    edges=defaultdict(set);negative=set();witnesses=[];names=set()
    for p in ps:
        a,b=p.subject,p.object;names.update((a,b))
        if p.quantifier=="all":edges[a].add(b)
        elif p.quantifier=="no":negative.update(((a,b),(b,a)))
        elif p.quantifier=="some":witnesses.append(({a,b},set()))
        elif p.quantifier=="some-not":witnesses.append(({a},{b}))
    if check_nonempty_classes:witnesses.extend(({a},set()) for a in sorted(names))
    def possible(seeds,forbidden):
        present=set(seeds);pending=deque(seeds)
        while pending:
            for b in edges[pending.popleft()]:
                if b not in present:present.add(b);pending.append(b)
        return not present&forbidden and not any(a in present and b in present for a,b in negative)
    return all(possible(a,b) for a,b in witnesses)

def select(req,observations):
    if req is None:return None
    relevant=_relevant(req,observations)
    if not relevant:return None
    ps=tuple(dict.fromkeys(r.proposition for r in relevant))
    # Vacuous class impossibility is not evidence about a real-world class.
    if not _model(ps,True):return None
    hits=[i for i,p in enumerate(req.choices) if not _model((*ps,p.complement()))]
    if len(hits)!=1:return None
    chosen=req.choices[hits[0]]
    # Minimize the original evidence set by deleting dispensable rows.
    used=list(relevant)
    for row in tuple(used):
        trial=[x for x in used if x!=row]
        if trial and not _model((*[x.proposition for x in trial],chosen.complement())):used=trial
    return hits[0],tuple(sorted({x.witness for x in used}))

def missing(req,observations):
    rs=_relevant(req,observations)
    if rs is None:return ()
    names=set(req.subjects)
    for r in rs:names.update((r.subject,r.object))
    return tuple((s,"quantified-class",inv) for s in sorted(names) for inv in (False,True))
