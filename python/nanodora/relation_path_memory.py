# SPDX-License-Identifier: Apache-2.0
"""Explicit directed multi-hop source relations; no unlicensed transitivity."""
from dataclasses import dataclass
from collections import defaultdict
import re
from .evidence_frames import entity, entities, sentences, norm, Witness

ROLES={w:w.replace(" ","-") for w in "capital|currency|official language|language|country|continent|birthplace|headquarters|location|owner|parent company|subsidiary|author|founder|inventor|discoverer|composer|creator|designer|publisher|manufacturer|producer|director|president|governor|leader|successor|predecessor|governing body|source|destination|supplier|customer|component|material|main ingredient|parent|child|spouse".split("|")}
ROLES.update({"capital city":"capital","place of birth":"birthplace","writer":"author"})
_STABLE={"author","founder","inventor","discoverer","composer","creator","designer","birthplace","director"}
_ACTIVE={
 "wrote":("author",True,"past"),"authored":("author",True,"past"),
 "founded":("founder",True,"past"),"invented":("inventor",True,"past"),
 "discovered":("discoverer",True,"past"),"composed":("composer",True,"past"),
 "created":("creator",True,"past"),"designed":("designer",True,"past"),
 "published":("publisher",True,"past"),"publishes":("publisher",True,"present"),
 "manufactured":("manufacturer",True,"past"),"manufactures":("manufacturer",True,"present"),
 "produced":("producer",True,"past"),"produces":("producer",True,"present"),
 "directed":("director",True,"past"),"owns":("owner",True,"present"),
 "owned":("owner",True,"past"),"succeeded":("successor",True,"past"),
 "preceded":("predecessor",True,"past"),"describes":("describes",False,"present"),
 "described":("describes",False,"past"),"introduces":("introduces",False,"present"),
 "introduced":("introduces",False,"past"),"contains":("component",False,"present"),
 "contained":("component",False,"past"),
}
_NEG_ACTIVE={
 "write":"author","author":"author","found":"founder","invent":"inventor",
 "discover":"discoverer","compose":"composer","create":"creator","design":"designer",
 "publish":"publisher","manufacture":"manufacturer","produce":"producer","direct":"director",
 "own":"owner","succeed":"successor","precede":"predecessor",
 "describe":"describes","introduce":"introduces","contain":"component",
}
_PASSIVE={
 "written by":"author","authored by":"author","founded by":"founder",
 "invented by":"inventor","discovered by":"discoverer","composed by":"composer",
 "created by":"creator","designed by":"designer","published by":"publisher",
 "manufactured by":"manufacturer","produced by":"producer","directed by":"director",
 "owned by":"owner","located in":"location","situated in":"location",
 "governed by":"governing-body","born in":"birthplace",
 "followed by":"successor","preceded by":"predecessor",
}
def _alt(words):
    return "|".join(map(re.escape,sorted(words,key=len,reverse=True)))
_R,_A,_P=_alt(ROLES),_alt(_ACTIVE),_alt(_PASSIVE)
_ART=r"(?:the |a |an )?"
_GENERIC={"entity","object","item","person","individual","place","thing"}

def _tense(rel,t):
    return "stable" if rel in _STABLE else ("past" if t in {"was","were","past"} else "present")

@dataclass(frozen=True,order=True)
class Fact:
    subject:str
    relation:str
    object:str
    tense:str
    positive:bool
    witness:Witness

@dataclass(frozen=True,order=True)
class Step:
    relation:str
    inverse:bool
    tense:str
    category:str|None=None

@dataclass(frozen=True)
class Request:
    mode:str
    anchor:str
    steps:tuple[Step,...]
    choices:tuple[str,...]
    query:str

def _fact(a,r,b,t,w,positive=True):
    a,b=entity(a),entity(b)
    return Fact(a,r,b,_tense(r,t),positive,w) if a and b and a!=b else None

def parse(source,text):
    for s,span in sentences(text):
        if re.search(r"\b(?:no longer|then|later|at the time|not only|supposedly|rumored)\b",s,re.I):
            continue
        w=Witness(source,span)
        if m:=re.fullmatch(rf"(.+?)[’']s ({_R}) (is|was|are|were) (not\s+)?(.+)",s,re.I):
            row=_fact(m[1],ROLES[norm(m[2])],m[5],norm(m[3]),w,not m[4])
        elif m:=re.fullmatch(rf"{_ART}({_R}) of (.+?) (is|was|are|were) (not\s+)?(.+)",s,re.I):
            row=_fact(m[2],ROLES[norm(m[1])],m[5],norm(m[3]),w,not m[4])
        elif m:=re.fullmatch(rf"(.+?) (is|was|are|were) (not\s+)?{_ART}({_R}) of (.+)",s,re.I):
            row=_fact(m[5],ROLES[norm(m[4])],m[1],norm(m[2]),w,not m[3])
        elif m:=re.fullmatch(rf"(.+?) (is|was|are|were) (not\s+)?({_P}) (.+)",s,re.I):
            row=_fact(m[1],_PASSIVE[norm(m[4])],m[5],norm(m[2]),w,not m[3])
        elif m:=re.fullmatch(rf"(.+?) (did|does|do) not ({_alt(_NEG_ACTIVE)}) (.+)",s,re.I):
            r=_NEG_ACTIVE[norm(m[3])]
            inv=r not in {"describes","introduces","component"}
            a,b=(m[4],m[1]) if inv else (m[1],m[4])
            row=_fact(a,r,b,"past" if norm(m[2])=="did" else "present",w,False)
        elif m:=re.fullmatch(rf"(.+?) ({_A}) (.+)",s,re.I):
            relation,inv,t=_ACTIVE[norm(m[2])]
            a,b=(m[3],m[1]) if inv else (m[1],m[3])
            row=_fact(a,relation,b,t,w)
        elif m:=re.fullmatch(r"(.+?) (is|was) (?:a|an) (city|town|village|country|province|state|region|island|university|school|museum|company|factory|hospital|river|mountain) (?:located |situated )?in (.+)",s,re.I):
            row=_fact(m[1],"location",m[4],norm(m[2]),w)
            classification=_fact(m[1],"class",m[3],norm(m[2]),w)
            if row and classification:
                yield classification
        elif m:=re.fullmatch(r"(.+?) (is|was|are|were) (not\s+)?(?:a|an) (.+)",s,re.I):
            row=_fact(m[1],"class",m[4],norm(m[2]),w,not m[3])
        elif m:=re.fullmatch(rf"([^,]+),\s+{_ART}({_R}) of ([^,]+),\s+(?:is|are) [^,]+",s,re.I):
            row=_fact(m[3],ROLES[norm(m[2])],m[1],"present",w)
        else:
            continue
        if row:
            yield row

def _step(r,inv,t,cat=None):
    return Step(r,inv,_tense(r,t),cat)

def _expression(raw,tense,depth=0):
    if depth>=5:
        return None
    s=norm(raw).strip(" ?")
    if m:=re.fullmatch(rf"(.+?)[’']s ({_R})",s):
        sub=_expression(m[1],tense,depth+1)
        return (sub[0],(*sub[1],_step(ROLES[m[2]],False,tense))) if sub else None
    if m:=re.fullmatch(rf"{_ART}({_R}) of (.+)",s):
        sub=_expression(m[2],tense,depth+1)
        return (sub[0],(*sub[1],_step(ROLES[m[1]],False,tense))) if sub else None
    if m:=re.fullmatch(rf"the (.+?) whose ({_R}) (is|was) (.+)",s):
        cat=entity(m[1])
        if not cat: return None
        sub=_expression(m[4],m[3],depth+1)
        return (sub[0],(*sub[1],_step(ROLES[m[2]],True,m[3],None if cat in _GENERIC else cat))) if sub else None
    if m:=re.fullmatch(rf"the (.+?) that (is|was) ({_P}) (.+)",s):
        cat=entity(m[1])
        if not cat: return None
        sub=_expression(m[4],m[2],depth+1)
        return (sub[0],(*sub[1],_step(_PASSIVE[m[3]],True,m[2],None if cat in _GENERIC else cat))) if sub else None
    if m:=re.fullmatch(rf"the (.+?) that ({_A}) (.+)",s):
        cat=entity(m[1])
        if not cat: return None
        rel,inv,t=_ACTIVE[m[2]]
        sub=_expression(m[3],t,depth+1)
        return (sub[0],(*sub[1],_step(rel,not inv,t,None if cat in _GENERIC else cat))) if sub else None
    if re.search(r"\b(?:whose|that|which|who)\b",s):
        return None
    a=entity(s)
    return (a,()) if a else None

def request(question,choices):
    q=norm(question).rstrip("?").strip()
    es=entities(choices)
    if len(es)<2 or len(q)>500:
        return None
    if m:=re.fullmatch(r"(?:what|who|which(?: of (?:the following|these))?) (is|was) (.+)",q):
        result=_expression(m[2],m[1])
    elif m:=re.fullmatch(rf"who ({_A}) (.+)",q):
        rel,inv,t=_ACTIVE[m[1]]
        sub=_expression(m[2],t)
        result=(sub[0],(*sub[1],_step(rel,not inv,t))) if sub else None
        if result and len(result[1])<2:
            return None
    elif m:=re.fullmatch(rf"(.+?) (is|was) {_ART}({_R}) of which (.+)",q):
        a,cat=entity(m[1]),entity(m[4])
        if not a or not cat:
            return None
        result=a,(_step(ROLES[m[3]],True,m[2],None if cat in _GENERIC else cat),)
    else:
        return None
    if not result or not 1<=len(result[1])<=4:
        return None
    a,steps=result
    return Request("relation-path",a,steps,es,a+" "+steps[0].relation.replace("-"," "))

def _walk(req,observations):
    rows=tuple(observations)
    forward=defaultdict(list);reverse=defaultdict(list)
    for r in rows:
        forward[r.subject,r.relation,r.tense].append(r)
        reverse[r.object,r.relation,r.tense].append(r)
    frontier={req.anchor:set()}
    needs=set()
    for step in req.steps:
        nxt=defaultdict(set)
        index=reverse if step.inverse else forward
        for node,trace in frontier.items():
            os=index[node,step.relation,step.tense]
            signs=defaultdict(set);witnesses=defaultdict(set)
            for row in os:
                edge=row.subject if step.inverse else row.object
                signs[edge].add(row.positive)
                if row.positive:
                    witnesses[edge].add(row.witness)
            if any(len(v)>1 for v in signs.values()):
                return None,()
            edges=[e for e,v in signs.items() if True in v]
            if not edges:
                needs.add((node,step.relation,step.inverse))
                continue
            for edge in sorted(edges):
                typ=set()
                if step.category:
                    t="past" if step.tense=="past" else "present"
                    group=[x for x in forward[edge,"class",t] if x.object==step.category]
                    polarity={r.positive for r in group}
                    if len(polarity)>1:
                        return None,()
                    if polarity=={False}:
                        continue
                    if not polarity:
                        needs.add((edge,"class",False))
                        continue
                    typ={r.witness for r in group if r.positive}
                nxt[edge].update(trace|witnesses[edge]|typ)
        if needs:
            return None,tuple(sorted(needs))
        if not nxt or len(nxt)>64:
            return None,()
        frontier=dict(nxt)
    if len(frontier)!=1:
        return None,()
    x,trace=next(iter(frontier.items()))
    return ((req.choices.index(x),tuple(sorted(trace))),()) if x in req.choices and trace else (None,())

def select(req,observations):
    return _walk(req,observations)[0]

def missing(req,observations):
    return _walk(req,observations)[1]
