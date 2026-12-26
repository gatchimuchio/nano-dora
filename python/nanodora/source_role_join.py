# SPDX-License-Identifier: Apache-2.0
"""Join independent directional role facts on a single, fixed subject."""
from dataclasses import dataclass
import re
from .evidence_frames import entity,norm
from .source_role_memory import VERBS,ROLES,BASE,_V,_R,_B,_WH,_KIND,parse,value,index,status

@dataclass(frozen=True)
class Request:
    mode:str
    relation:str
    constraints:tuple
    choices:tuple
    query:str

def _constraints(raw):
    parts=re.split(r",?\s+and\s+(?:(?:that|which)\s+)?",raw)
    if not 1<=len(parts)<=5:return ()
    out=[]
    for part in parts:
        m=re.fullmatch(rf"({_V}) (.+)",part)
        if m:r,raw,p=VERBS[m[1]],m[2],True
        else:
            m=re.fullmatch(rf"(?:does|do) not ({_B}) (.+)",part)
            if not m:return ()
            r,raw,p=BASE[m[1]],m[2],False
        b=value(raw,r)
        if not b:return ()
        out.append((r,b,p))
    if len(set(out))!=len(out) or any((r,b,not p) in out for r,b,p in out):return ()
    return tuple(out)
def request(question,choices):
    q=norm(question).rstrip("?:. ")
    if len(q)>700 or not 2<=len(choices)<=26:return None
    m=re.fullmatch(rf"{_WH}(?: {_KIND})? ((?:{_V}|does not {_B}) .+)",q)
    if m:
        cs=_constraints(m[1]);opts=tuple(entity(c) for c in choices)
        if len(cs)>=2 and all(opts) and len(set(opts))==len(opts):
            return Request("role-join-subject","",cs,opts," ".join(b+" "+r for r,b,_ in cs))
    m=re.fullmatch(rf"{_WH} (?:is|are) (?:the )?({_R}) of (?:the )?{_KIND} (?:that|which) (.+)",q)
    if m:
        r=ROLES[m[1]];cs=_constraints(m[2]);opts=tuple(value(c,r) for c in choices)
        if cs and all(opts) and len(set(opts))==len(opts):
            return Request("role-join-value",r,cs,opts," ".join(b+" "+rel for rel,b,_ in cs)+" "+r)
    return None

def select(req,observations):
    if req is None or len(observations)>768:return None
    idx=index(observations)
    candidates=req.choices if req.mode=="role-join-subject" else tuple(sorted({r.subject for r in observations}))
    hits=[]
    for a in candidates:
        proof=set();valid=True
        for r,b,p in req.constraints:
            s,conflict=status(idx,a,r,b)
            if conflict:return None
            if not s or s[0]!=p:valid=False;break
            proof.update(s[1])
        if valid:hits.append((a,proof))
    if req.mode=="role-join-subject":
        if len(hits)!=1:return None
        a,p=hits[0];return req.choices.index(a),tuple(sorted(p))
    if len(hits)!=1:return None
    a,p=hits[0];matches=[]
    for i,b in enumerate(req.choices):
        s,conflict=status(idx,a,req.relation,b)
        if conflict:return None
        if s and s[0]:matches.append((i,tuple(sorted(p|set(s[1])))))
    return matches[0] if len(matches)==1 else None
def missing(req,observations):
    if req.mode!="role-join-value":return ()
    idx=index(observations);subjects=sorted({r.subject for r in observations})
    out=[]
    for a in subjects:
        if all((s:=status(idx,a,r,b))[0] is not None and s[0][0]==p and not s[1] for r,b,p in req.constraints):
            out.append((a,req.relation,False))
    return tuple(out)
