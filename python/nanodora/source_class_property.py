# SPDX-License-Identifier: Apache-2.0
"""Inherit explicitly universal/definitional features through sourced classes.

Ordinary instance observations do not become class-wide properties. Negative
features and disjoint classes can refute hypotheses; missing evidence cannot.
"""
from collections import defaultdict,deque
from dataclasses import dataclass
import re
from .evidence_frames import entity,entities,norm,sentences,Witness
from .source_feature_memory import Feature,_description
from . import source_feature_memory as feature,source_quantified_taxonomy as taxonomy

@dataclass(frozen=True,order=True)
class Fact:
    subject:str
    relation:str
    object:str
    positive:bool
    universal:bool
    witness:Witness

@dataclass(frozen=True)
class Request:
    mode:str
    alternatives:tuple[tuple[str,tuple[Feature,...]],...]
    query:str

def _as_feature(f):
    return Feature(f.relation,taxonomy.category(f.object) if f.relation=="class" else f.object,f.positive)

def parse(source,text):
    # Existing ground feature parsing remains ground, except explicitly
    # declared subclasses. An individual's property does not generalize.
    for r in feature.parse(source,text):
        rel="class" if r.relation=="subclass" else r.relation
        obj=taxonomy.category(r.object) if rel=="class" else r.object
        subj=taxonomy.category(r.subject) if r.relation=="subclass" else r.subject
        if subj and obj:
            yield Fact(subj,rel,obj,r.positive,r.relation=="subclass",r.witness)
    for r in taxonomy.parse(source,text):
        p=r.proposition
        if p.quantifier in {"all","no"}:
            yield Fact(p.subject,"class",p.object,p.quantifier=="all",True,r.witness)
            if p.quantifier=="no":
                yield Fact(p.object,"class",p.subject,False,True,r.witness)
    for line,span in sentences(text):
        w=Witness(source,span);s=norm(line)
        m=re.fullmatch(r"(all|every|each|no) (.+?) ((?:has|have|contains?|uses?|produces?|requires?|includes?|supports?|exhibits?|regulates?|inhibits?|activates?|stores?|transports?|lacks?|does not|do not|is|are)\b.*)",s)
        if m:
            subj=taxonomy.category(m[2]);fs=_description(m[3])
            if subj and fs and (m[1]!="no" or len(fs)==1):
                for f0 in fs:
                    f=_as_feature(f0)
                    if f.object:yield Fact(subj,f.relation,f.object,f.positive if m[1]!="no" else not f.positive,True,w)
        # An explicitly labelled glossary definition with genus and full
        # differentia constrains every member of the defined class.
        if m:=re.fullmatch(r"([^:]+):\s*(?:a|an) (.+?) (?:that|which) (.+)",s):
            subj=taxonomy.category(m[1]);gen=taxonomy.category(re.sub(r"^(?:type|kind|class|form) of ","",m[2]))
            fs=_description(m[3])
            if subj and gen and subj!=gen and fs:
                yield Fact(subj,"class",gen,True,True,w)
                for f0 in fs:
                    f=_as_feature(f0)
                    if f.object:yield Fact(subj,f.relation,f.object,f.positive,True,w)

def request(question,choices):
    old=feature.request(question,choices)
    if old:
        fs=tuple(_as_feature(f) for f in old.features)
        if all(f.object for f in fs):
            return Request("inherited-class-features",tuple((s,fs) for s in old.choices),old.query)
    q=norm(question).strip(" ?")
    h=r"which(?: of (?:the following|these))?(?: one)?"
    if m:=re.fullmatch(rf"{h}(?: ([\w -]+?))?? ((?:does not |has |have |contains? |uses? |produces? |requires? |includes? |supports? |exhibits? |regulates? |inhibits? |activates? |stores? |transports? |lacks? |is |are ).+)",q):
        cs=entities(choices);fs=tuple(_as_feature(f) for f in _description(m[2]))
        if cs and fs and all(f.object for f in fs):
            label=taxonomy.category(m[1] or "")
            if label and label not in {"item","entity","object","term","concept","class","category","type"}:
                fs=(Feature("class",label),*fs)
            return Request("inherited-class-features",tuple((s,fs) for s in cs)," ".join(f.object for f in fs))
    if m:=re.fullmatch(rf"{h}(?: (?:statement|claim|description))? is (?:true|correct|false|incorrect) (?:about|regarding) (.+)",q):
        topic=entity(m[1])
        if not topic:return None
        neg=bool(re.search(r"\bis (?:false|incorrect)\b",q));alts=[]
        for c in choices:
            parsed=tuple(feature.parse("candidate",c))
            if not parsed or any(r.subject!=topic or r.relation=="subclass" for r in parsed) or neg and len(parsed)!=1:return None
            fs=tuple(_as_feature(Feature(r.relation,r.object,r.positive!=neg)) for r in parsed)
            if not all(f.object for f in fs):return None
            alts.append((topic,fs))
        if len(set(alts))==len(alts):return Request("inherited-class-statements",tuple(alts),topic+" properties")
    return None

def _index(rows):
    actual=defaultdict(list);universal=defaultdict(list)
    for r in rows:(universal if r.universal else actual)[r.subject].append(r)
    return actual,universal

def _proof(s,fs,actual,universal):
    evidence=defaultdict(set);classes={};todo=deque()
    def put(r,path):
        key=Feature(r.relation,r.object,r.positive)
        evidence[key].update((*path,r.witness))
        if r.relation=="class" and r.positive and r.object not in classes:
            classes[r.object]=tuple(sorted(evidence[key]));todo.append(r.object)
    for r in actual[s]:put(r,())
    # A named class can be queried directly; its universal observations are
    # applicable, not unrelated ground observations of other individuals.
    c=taxonomy.category(s)
    if c in universal and c not in classes:classes[c]=();todo.append(c)
    while todo:
        a=todo.popleft()
        for r in universal[a]:put(r,classes[a])
        if len(classes)>96:return None,True
    if any(Feature(f.relation,f.object,not f.positive) in evidence for f in evidence):return None,True
    if not all(f in evidence for f in fs):return None,False
    return tuple(sorted(set().union(*(evidence[f] for f in fs)))),False

def select(req,observations):
    if req is None:return None
    rows=tuple(observations)
    if len(rows)>512:return None
    actual,universal=_index(rows);hits=[]
    for i,(s,fs) in enumerate(req.alternatives):
        proof,conflict=_proof(s,fs,actual,universal)
        if conflict:return None
        if proof:
            # A new derivation must actually use an explicit universal source.
            if any(r.universal and r.witness in proof for r in rows):hits.append((i,proof))
            else:
                # Directly proven alternatives still compete: do not exclude
                # one merely because it lacks the newly added path.
                hits.append((i,proof))
    if len(hits)!=1:return None
    i,proof=hits[0]
    if not any(r.universal and r.witness in proof for r in rows):return None
    return i,proof

def missing(req,observations):
    actual,universal=_index(observations);names={s for s,_ in req.alternatives}
    pending=deque(names)
    while pending:
        s=pending.popleft()
        for r in (*actual[s],*universal[taxonomy.category(s)]):
            if r.relation=="class" and r.positive and r.object not in names:
                names.add(r.object);pending.append(r.object)
        if len(names)>96:return ()
    return tuple((s,"class-property",False) for s in sorted(names))
