# SPDX-License-Identifier: Apache-2.0
"""Evidence-bound application of universal category rules to explicit cases.

A rule binds its own category and role, preserving sufficient versus necessary
direction. Only observed case literals and exact dimensioned thresholds are
evaluated. No default-negation, arbitrary analogy or inferred case attributes.
"""
from dataclasses import dataclass
from collections import defaultdict
import re
from .evidence_frames import entity, entities, norm, Witness
from .quantity_comparison_memory import scalar, attribute, Scalar

_SUBJECT = r"(?:a|an|any|every|each|the)"
_CASE_HEAD = re.compile(r"^(?:consider|suppose|assume)\s+", re.I)
_ASK = re.compile(r"^(?:which(?: of (?:the following|these))? (?:classification|category|type|class|status)"
                  r" (?:applies to|describes|fits) (?:the|this) (.+)|"
                  r"how (?:should|would) (?:the|this) (.+?) be classified|"
                  r"what (?:type|category|class) of (.+?) is this)\??$",re.I)
_NEG_SCOPE = re.compile(r"\b(?:according to|hypothetical|fictional|allegedly|approximately|"
                        r"estimated|likely|possibly|might|may|unless|rather than|except|"
                        r"although|despite|even if|only when|in general|typically)\b",re.I)
_CMP = {"at least":">=","no less than":">=","at most":"<=","no more than":"<=",
        "more than":">","greater than":">","less than":"<","below":"<","above":">",
        "equal to":"=","exactly":"="}
_CMP_ALT="|".join(sorted(_CMP,key=len,reverse=True))
_ATTR=r"[\w][\w -]{0,80}"
_REL={"has":"has","have":"has","contains":"contains","contain":"contains","has no":"has",
      "does not have":"has","does not contain":"contains","is":"is","are":"is",
      "is not":"is","are not":"is"}


@dataclass(frozen=True)
class Condition:
    relation:str
    operand:str
    comparison:str="="
    value:Scalar|None=None
    positive:bool=True


@dataclass(frozen=True)
class Rule:
    category:str
    label:str
    conditions:tuple[Condition,...]
    connective:str
    sufficient:bool
    necessary:bool
    witness:Witness


@dataclass(frozen=True)
class Query:
    mode:str
    category:str
    choices:tuple[str,...]
    facts:tuple[Condition,...]
    query:str
    span:str


def condition(raw, *, scenario=False):
    s=norm(raw).strip(" .")
    if s.startswith("it "):
        s=s[3:]
    if m:=re.fullmatch(rf"(?:has|have) (?:a|an|the) ({_ATTR}) of ({_CMP_ALT}) (.+)",s):
        if scenario:
            return None
        a,v=attribute(m[1]),scalar(m[3])
        if a and v:
            return Condition("value",a,_CMP[m[2]],v)
    if m:=re.fullmatch(rf"(?:has|have) (?:a|an|the) ({_ATTR}) of (.+)",s):
        a,v=attribute(m[1]),scalar(m[2])
        if a and v:
            return Condition("value",a,"=",v)
    for op in sorted(_REL,key=len,reverse=True):
        if s.startswith(op+" "):
            operand=entity(s[len(op)+1:])
            if operand:
                return Condition(_REL[op],operand,positive=op not in {"has no","does not have","does not contain","is not","are not"})
    return None


def conditions(raw,*,scenario=False):
    s=norm(raw)
    if _NEG_SCOPE.search(s) or len(s)>480:
        return None
    # Missing repeated verbs must not be silently inferred. Conditions
    # preserve their explicit roles even for homogeneous conjunctions.
    ands=bool(re.search(r"\band\b",s))
    ors=bool(re.search(r"\bor\b",s))
    if ands and ors or scenario and ors:
        return None
    pieces=re.split(r"\s+(?:and|or)\s+",s)
    ps=tuple(condition(p,scenario=scenario) for p in pieces)
    if not all(ps) or not 1<=len(ps)<=8:
        return None
    return ps,"or" if ors else "and"


def parse(source,text):
    if not isinstance(text,str) or len(text)>120000 or re.search(r'["“”«»]|'+_NEG_SCOPE.pattern,text,re.I):
        return
    for raw in re.split(r"(?<=[.!?])\s+|[\r\n]+",text.strip()):
        if not raw or raw.endswith(("?","!")) or len(raw)>500 or re.search(r"[;!?]",raw):
            continue
        s=norm(raw).rstrip(".")
        m=re.fullmatch(rf"{_SUBJECT} (.+?) (?:is classified as|is considered|qualifies as|is) (.+?) "
                       r"(if and only if|only if|if) (.+)",s)
        if m:
            cat,label,mode,body=m.groups()
            sufficient=mode in {"if","if and only if"}
            necessary=mode in {"only if","if and only if"}
        elif m:=re.fullmatch(rf"{_SUBJECT} (.+?) (?:that|which) (.+?) (?:is classified as|qualifies as|is) (?:a |an )?(.+)",s):
            cat,body,label=m.groups()
            sufficient,necessary=True,False
        else:
            continue
        cat,label=entity(cat),entity(label)
        parsed=conditions(body)
        if cat and label and parsed:
            yield Rule(cat,label,parsed[0],parsed[1],sufficient,necessary,Witness(source,raw.strip()))


def request(question,choices):
    es=entities(choices)
    if not es or len(question)>900 or _NEG_SCOPE.search(question) or re.search(r'["“”«»]',question):
        return None
    parts=re.split(r"(?<=[.!?])\s+|[\r\n]+",question.strip())
    if len(parts)<2:
        return None
    ask=_ASK.fullmatch(parts[-1].strip())
    if not ask:
        return None
    category=entity(next(p for p in ask.groups() if p))
    if not category:
        return None
    ps=[]
    for i,s in enumerate(parts[:-1]):
        s=norm(_CASE_HEAD.sub("",s.strip())).rstrip(".")
        # First premise explicitly identifies the role. Later "it" refers
        # only to this unique subject; no unbound subject shift is accepted.
        if m:=re.fullmatch(rf"{_SUBJECT}\s+(.+?)\s+((?:has|have|contains|contain|does not have|does not contain|is|are)\b.*)",s):
            if entity(m[1])!=category:
                return None
            body=m[2]
        elif i>0 and s.startswith("it "):
            body=s
        else:
            return None
        parsed=conditions(body,scenario=True)
        if not parsed:
            return None
        ps.extend(parsed[0])
    if not ps or len(ps)>32:
        return None
    return Query("conditional-classification",category,es,tuple(ps),category+" classification criteria",question)


def compare(a,b,operator):
    if a.dimension!=b.dimension:
        return None
    x,y=a.value,b.value
    return {"=":x==y,">=":x>=y,"<=":x<=y,">":x>y,"<":x<y}[operator]


def truth(p,boolean,numeric):
    if p.relation=="value":
        known=numeric.get(p.operand)
        if known is None:
            return None
        return compare(known,p.value,p.comparison)
    val=boolean.get((p.relation,p.operand))
    return None if val is None else val==p.positive


def select(req,observations):
    b=defaultdict(set); measures=defaultdict(set)
    for fact in req.facts:
        if fact.relation=="value":
            measures[fact.operand].add(fact.value)
        else:
            b[fact.relation,fact.operand].add(fact.positive)
    if any(len(v)!=1 for v in b.values()) or any(len(v)!=1 for v in measures.values()):
        return None
    boolean={k:next(iter(v)) for k,v in b.items()}
    numeric={k:next(iter(v)) for k,v in measures.items()}
    positive=defaultdict(set); negative=defaultdict(set)
    for r in observations:
        if r.category!=req.category:
            continue
        vals=tuple(truth(c,boolean,numeric) for c in r.conditions)
        is_true=all(v is True for v in vals) if r.connective=="and" else any(v is True for v in vals)
        is_false=any(v is False for v in vals) if r.connective=="and" else all(v is False for v in vals)
        if r.sufficient and is_true:
            positive[r.label].add(r.witness)
        if r.necessary and is_false:
            negative[r.label].add(r.witness)
    if any(positive[k] and negative[k] for k in req.choices):
        return None
    hits=[i for i,c in enumerate(req.choices) if positive[c]]
    if len(hits)!=1:
        return None
    # Keep explicit case premise alongside every independently sourced rule.
    return hits[0],tuple(sorted(positive[req.choices[hits[0]]]|{Witness("question",req.span)}))
