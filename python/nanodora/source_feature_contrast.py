# SPDX-License-Identifier: Apache-2.0
"""Compare independently observed features; absence requires a negative witness."""
from dataclasses import dataclass
import re
from .evidence_frames import entity,norm
from .source_feature_memory import Feature,parse,_description,Request as FeatureRequest,select as feature_select

@dataclass(frozen=True)
class Request:
    mode:str
    subjects:tuple[str,str]
    choices:tuple[tuple[Feature,...],...]
    query:str

def _choice(raw):
    c=norm(raw).strip(" .")
    if m:=re.fullmatch(r"(presence|possession|absence|lack) of (.+)",c):
        obj=entity(m[2]);return (Feature("has",obj,m[1] in {"presence","possession"}),) if obj else ()
    return _description(re.sub(r"^(?:both )?(?:of them )?","",c))

def request(question,choices):
    q=norm(question).strip(" ?")
    h=r"which(?: of (?:the following|these))?(?: (?:feature|property|characteristic|statement|condition|description))?"
    forms=(
        ("shared-feature",rf"{h} (?:is shared by|is true of|applies to|is common to) (?:both )?(.+?) and (.+)"),
        ("shared-feature",rf"{h} (?:do|does) (.+?) and (.+?) (?:share|have in common)"),
        ("distinct-feature",rf"{h} (?:distinguishes|differentiates) (.+?) (?:from|and) (.+)"),
        ("exclusive-feature",rf"{h} (?:is|holds) true of (.+?) but not (.+)"),
    )
    for mode,pattern in forms:
        if m:=re.fullmatch(pattern,q):
            a,b=map(entity,m.groups());fs=tuple(_choice(c) for c in choices)
            if a and b and a!=b and len(fs)>=2 and all(fs) and len(set(fs))==len(fs):
                return Request(mode,(a,b),fs,a+" "+b+" properties")
    return None

def select(req,observations):
    if req is None:return None
    rows=tuple(observations)
    if len(rows)>512:return None
    def prove(s,fs):
        return feature_select(FeatureRequest("feature-intersection",tuple(fs),(s,),False,""),rows)
    a,b=req.subjects;hits=[]
    for i,features in enumerate(req.choices):
        pa,pb=prove(a,features),prove(b,features)
        if req.mode=="shared-feature":
            if pa and pb:hits.append((i,tuple(sorted(set(pa[1]+pb[1])))))
        elif len(features)==1:
            f=features[0];opposite=(Feature(f.relation,f.object,not f.positive),)
            na,nb=prove(a,opposite),prove(b,opposite)
            if pa and nb:hits.append((i,tuple(sorted(set(pa[1]+nb[1])))))
            elif req.mode=="distinct-feature" and na and pb:
                hits.append((i,tuple(sorted(set(na[1]+pb[1])))))
    return hits[0] if len(hits)==1 else None
