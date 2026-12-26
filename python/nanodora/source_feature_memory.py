# SPDX-License-Identifier: Apache-2.0
"""Source-bound feature intersections across independently attested descriptions."""
from dataclasses import dataclass
from collections import defaultdict,deque
import re
from .evidence_frames import entity,entities,sentences,norm,Witness

@dataclass(frozen=True,order=True)
class Feature:
    relation:str
    object:str
    positive:bool=True

@dataclass(frozen=True,order=True)
class Fact:
    subject:str
    relation:str
    object:str
    positive:bool
    witness:Witness

@dataclass(frozen=True)
class Request:
    mode:str
    features:tuple[Feature,...]
    choices:tuple[str,...]
    negate:bool
    query:str

_VERBS={
 "has":"has","have":"has","having":"has","contains":"contains","contain":"contains","containing":"contains",
 "uses":"uses","use":"uses","using":"uses","produces":"produces","produce":"produces","producing":"produces",
 "requires":"requires","require":"requires","requiring":"requires","includes":"includes","include":"includes","including":"includes",
 "exhibits":"exhibits","exhibit":"exhibits","exhibiting":"exhibits","supports":"supports","support":"supports","supporting":"supports",
 "inhibits":"inhibits","inhibit":"inhibits","inhibiting":"inhibits","activates":"activates","activate":"activates","activating":"activates",
 "stores":"stores","store":"stores","storing":"stores","transports":"transports","transport":"transports","transporting":"transports",
 "regulates":"regulates","regulate":"regulates","regulating":"regulates","lacks":"has","lack":"has","lacking":"has",
 "is characterized by":"characteristic","are characterized by":"characteristic","characterized by":"characteristic",
 "is used for":"used-for","are used for":"used-for","used for":"used-for",
}
_NEG_VERBS={k:v for k,v in _VERBS.items() if k in {"have","contain","use","produce","require","include","exhibit","support","inhibit","activate","store","transport","regulate"}}
def _alt(d):return "|".join(map(re.escape,sorted(d,key=len,reverse=True)))
_V,_N=_alt(_VERBS),_alt(_NEG_VERBS)

def _feature(raw):
    s=norm(raw).strip(" .,")
    if m:=re.fullmatch(r"(?:is|are|being) (not )?(?:a|an) (.+)",s):
        v=entity(m[2]);return Feature("class",v,not m[1]) if v else None
    if m:=re.fullmatch(rf"(?:does|do) not ({_N}) (.+)",s):
        v=entity(m[2]);return Feature(_NEG_VERBS[m[1]],v,False) if v else None
    if m:=re.fullmatch(rf"({_V}) (.+)",s):
        v=entity(m[2]);return Feature(_VERBS[m[1]],v,m[1] not in {"lacks","lack","lacking"}) if v else None
    if m:=re.fullmatch(r"(?:is|are|being) (not )?(.+)",s):
        v=entity(m[2]);return Feature("state",v,not m[1]) if v else None
    return None

def _features(raw):
    if re.search(r"\b(?:or|but|although|unless|despite|if|while|when|only|usually|often|sometimes|generally|typically|approximately|former|currently)\b",raw,re.I):return ()
    parts=re.split(r",?\s+and\s+(?:(?:that|which)\s+)?",raw)
    if not 1<=len(parts)<=6:return ()
    xs=tuple(_feature(p) for p in parts)
    return xs if all(xs) and len(set(xs))==len(xs) else ()

def _description(raw):
    m=re.fullmatch(r"(?:is |are )?characterized by (?:both )?(.+)",norm(raw))
    if m:
        parts=re.split(r",\s*(?:and\s+)?|\s+and\s+",m[1])
        if len(parts)>1:
            values=tuple(entity(p) for p in parts)
            if (2<=len(parts)<=6 and all(values) and len(set(values))==len(values)
                and (all(len(v.split())==1 for v in values) or all(re.match(r"(?:a|an|the) ",p) for p in parts))):
                return tuple(Feature("characteristic",v) for v in values)
            return ()
    return _features(raw)

def parse(source,text):
    for s,span in sentences(text):
        w=Witness(source,span)
        if m:=re.fullmatch(r"([^:]+):\s*((?:a|an) .+?)",s,re.I):
            if entity(m[1]) and re.search(r"\b(?:that|which|with)\b",m[2],re.I):
                s=m[1]+" is "+m[2]
        if m:=re.fullmatch(r"(.+?) (?:is|are) (not )?(?:a |an )?(?:type|kind|subclass) of (.+)",s,re.I):
            a,b=entity(m[1]),entity(m[3])
            if a and b and a!=b:yield Fact(a,"subclass",b,not m[2],w)
            continue
        if m:=re.fullmatch(r"(.+?) (?:is|are) (?:a|an) (.+?) with (.+)",s,re.I):
            a,b,c=map(entity,m.groups())
            if a and b and c and not re.search(r"\b(?:process|method|event|reaction|action|technique|operation|procedure)\b",b):
                yield Fact(a,"class",b,True,w)
                yield Fact(a,"has",c,True,w)
                continue
        if m:=re.fullmatch(r"(.+?) (?:is|are) (?:a|an) (.+?) (?:that|which) (.+)",s,re.I):
            a,b=entity(m[1]),entity(m[2]);fs=_description(m[3])
            if a and b and fs:
                yield Fact(a,"class",b,True,w)
                for f in fs:yield Fact(a,f.relation,f.object,f.positive,w)
            continue
        if m:=re.fullmatch(rf"(.+?) ((?:does|do) not (?:{_N}) .+|(?:{_V}|is|are) .+)",s,re.I):
            a=entity(m[1]);fs=_description(m[2])
            if a and fs:
                for f in fs:yield Fact(a,f.relation,f.object,f.positive,w)

def request(question,choices):
    q=norm(question).strip(" ?");es=entities(choices)
    if len(es)<2 or len(q)>550:return None
    h=r"which(?: of (?:the following|these))?(?: one)?"
    m=re.fullmatch(rf"{h}(?: ([\w -]+?))?? is (?:a|an) (.+?) (?:that|which) (.+)",q)
    if m:
        genus=entity(m[2]);fs=_description(m[3])
        if not genus or not fs:return None
        fs=(Feature("class",genus),*fs)
        if m[1] and m[1] not in {"entity","object","item","concept","term"}:
            a=entity(m[1])
            if a and a!=genus:fs=(Feature("class",a),*fs)
    else:
        m=re.fullmatch(rf"{h}(?: ([\w -]+?))?? ((?:does not (?:{_N})|{_V}|is|are) .+)",q)
        if not m:return None
        fs=_description(m[2])
        if m[1] and m[1] not in {"entity","object","item","concept","term"}:
            a=entity(m[1])
            if a:fs=(Feature("class",a),*fs)
    if not 2<=len(fs)<=7 or len(set(fs))!=len(fs):return None
    return Request("feature-intersection",tuple(fs),es,False," ".join(f.object for f in fs))

def select(req,observations):
    if req is None:return None
    rows=tuple(observations)
    if len(rows)>512:return None
    index=defaultdict(set);proof=defaultdict(set);classes=defaultdict(list)
    for r in rows:
        key=(r.subject,r.relation,r.object)
        index[key].add(r.positive)
        if r.positive:proof[key].add(r.witness)
        if r.relation in ("class","subclass"):classes[r.subject].append(r)
    def classify(s,c):
        neg=False
        seen={s};todo=deque([(s,())]);positive=set()
        while todo:
            a,trace=todo.popleft()
            for r in sorted(classes[a]):
                if a!=s and r.relation!="subclass":continue
                if r.object==c:
                    if r.positive:positive.update((*trace,r.witness))
                    elif a==s and r.relation=="class":neg=True
                if r.positive and False in index[a,r.relation,r.object]:
                    return {r.witness},True
                if r.positive and r.object not in seen:
                    seen.add(r.object);todo.append((r.object,(*trace,r.witness)))
        return positive,neg
    hits=[]
    for i,s in enumerate(req.choices):
        results=[];witness=set()
        for f in req.features:
            if f.relation=="class":
                pos,negative=classify(s,f.object)
                signs=({True} if pos else set())|({False} if negative else set())
                trace=pos
                if not f.positive:
                    trace={r.witness for r in classes[s] if r.object==f.object and not r.positive}
            else:
                key=(s,f.relation,f.object);signs=index[key]
                trace=proof[key] if f.positive else {r.witness for r in rows if (r.subject,r.relation,r.object)==key and not r.positive}
            if len(signs)>1:return None
            if signs=={f.positive} and trace:witness.update(trace);results.append(True)
            else:results.append(False)
        if all(results):hits.append((i,tuple(sorted(witness))))
    return hits[0] if len(hits)==1 else None

def missing(req,observations):
    seen=defaultdict(set)
    for r in observations:seen[r.subject,r.relation].add((r.object,r.positive))
    need=set()
    for c in req.choices:
        for f in req.features:
            if f.relation=="class":
                parents=seen[c,"class"]|seen[c,"subclass"]
                if (f.object,True) not in parents:
                    if not parents:need.add((c,"class",False))
                    for parent,positive in parents:
                        if positive and (f.object,True) not in seen[parent,"subclass"]:
                            need.add((parent,"class",False))
            elif (f.object,f.positive) not in seen[c,f.relation] and (f.object,not f.positive) not in seen[c,f.relation]:
                need.add((c,f.relation,False))
    return tuple(sorted(need))
