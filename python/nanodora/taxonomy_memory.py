# SPDX-License-Identifier: Apache-2.0
"""Explicit classifications, closed-set complements and ordered stage lists.

Open lists support membership only. An exhaustive list must be explicitly
marked complete or give an exact cardinality that matches its named members.
No failure to retrieve a member establishes its absence.
"""
from dataclasses import dataclass
import re
from .evidence_frames import entity, entities, sentences, Witness, norm

_ROLES={"type":"type","kind":"type","category":"type","form":"form","stage":"stage",
        "phase":"phase","step":"step","component":"component","element":"element","part":"part",
        "branch":"branch","level":"level","principle":"principle","factor":"factor","example":"example"}
_PLURALS={r+("es" if r=="branch" else "s"):v for r,v in _ROLES.items()}
_PLURALS["categories"]="type"
_PLURALS.pop("categorys",None)
_WORDS={w:i for i,w in enumerate("zero one two three four five six seven eight nine ten eleven twelve".split())}
_ROLE_ALT="|".join(sorted(_ROLES,key=len,reverse=True))
_PLURAL_ALT="|".join(sorted(_PLURALS,key=len,reverse=True))
_NUM=r"(?:\d{1,2}|"+ "|".join(_WORDS)+")"


@dataclass(frozen=True)
class Taxon:
    subject:str
    role:str
    members:tuple[str,...]
    exhaustive:bool
    ordered:bool
    witness:Witness
    positive:bool=True


@dataclass(frozen=True)
class Query:
    mode:str
    subject:str
    role:str
    choices:tuple[str,...]
    pivot:str|None
    query:str


def _list(raw):
    s=raw.strip()
    # Delimiters must be explicit; no arbitrary splitting of attributes.
    parts=re.split(r",\s*(?:and\s+)?|\s+and\s+",s,flags=re.I)
    return entities(parts)


def parse(source,text):
    for s,span in sentences(text):
        w=Witness(source,span)
        # Glued prose or a structured chapter list with one heading.
        m=re.fullmatch(rf"(?:the )?(?P<count>(?:all|exactly\s+{_NUM}|{_NUM})\s+)?"
                       rf"(?P<role>{_PLURAL_ALT}) of (?P<subject>.+?)\s+"
                       rf"(?P<op>are|include|consist of|comprise)\s*:?[ ]*"
                       r"(?:(?P<order>in (?:the )?(?:following )?order)\s*:\s*)?"
                       r"(?P<items>.+)",s,re.I)
        if m:
            subject=entity(m["subject"]); members=_list(m["items"])
            count=norm(m["count"] or "").removeprefix("exactly ")
            ordered=bool(m["order"]); op=norm(m["op"])
            n=int(count) if count.isdigit() else _WORDS.get(count)
            if not subject or not members or len(members)<2 or n is not None and n!=len(members):
                continue
            closed=op!="include" and (count=="all" or n is not None or op in {"consist of","comprise"})
            if ordered and m["role"].casefold() not in {"stages","phases","steps","levels"}:
                ordered=False
            yield Taxon(subject,_PLURALS[norm(m["role"])],members,closed,ordered,w)
            continue
        if m:=re.fullmatch(rf"(.+?)\s+(?:is|are)\s+(not\s+)?(?:a|an|one)\s+({_ROLE_ALT})\s+of\s+(.+)",s,re.I):
            item,subject=entity(m[1]),entity(m[4])
            if item and subject:
                yield Taxon(subject,_ROLES[norm(m[3])],(item,),False,False,w,not bool(m[2]))


def request(question,choices):
    q=norm(question).rstrip("?").strip()
    es=entities(choices)
    if len(es)<2:
        return None
    m=re.fullmatch(rf"which(?: of (?:the following|these))? (?:is|are) (?P<neg>not\s+)?"
                   rf"(?:a|an|one) (?P<role>{_ROLE_ALT}) of (?P<subject>.+)",q)
    if m:
        s=entity(m["subject"])
        if s:
            return Query("nonmember" if m["neg"] else "member",s,_ROLES[m["role"]],es,None,s+" "+m["role"]+" classification")
    if m:=re.fullmatch(rf"which(?: of (?:the following|these))? of the (?:{_PLURAL_ALT}) of (.+?) (?:comes|occurs) (first|last)",q):
        # Require explicit role, not just a generic ordering of candidates.
        role=re.search(rf"of the ({_PLURAL_ALT}) of ",q)
        s=entity(m[1])
        if role and s:
            return Query(m[2],s,_PLURALS[role[1]],es,None,s+" "+role[1]+" order")
    m=re.fullmatch(rf"which(?: of (?:the following|these))? ({_ROLE_ALT}) of (.+?) (?:comes|occurs) (first|last|immediately before|immediately after)(?: (.+))?",q)
    if m:
        s,pivot=entity(m[2]),entity(m[4]) if m[4] else None
        if s and ((m[3] in {"first","last"} and not pivot) or
                  (m[3].startswith("immediately ") and pivot)):
            return Query(m[3],s,_ROLES[m[1]],es,pivot,s+" "+m[1]+" order")
    return None


def select(req,observations):
    relevant=tuple(o for o in observations if (o.subject,o.role)==(req.subject,req.role))
    rows=tuple(o for o in relevant if o.positive)
    negatives={x for o in relevant if not o.positive for x in o.members}
    if not rows:
        return None
    known=set(x for o in rows for x in o.members)
    if known & negatives:
        return None
    closed={frozenset(o.members) for o in rows if o.exhaustive}
    if len(closed)>1 or closed and not known.issubset(next(iter(closed))):
        return None
    if req.mode=="member":
        hits=[i for i,c in enumerate(req.choices) if c in known]
        if len(hits)!=1:
            return None
        i=hits[0]
        witnesses={o.witness for o in rows if req.choices[i] in o.members}
    elif req.mode=="nonmember":
        if not closed:
            return None
        hits=[i for i,c in enumerate(req.choices) if c not in next(iter(closed))]
        if len(hits)!=1:
            return None
        i=hits[0]
        witnesses={o.witness for o in rows if o.exhaustive}
    else:
        sequences={o.members for o in rows if o.ordered and o.exhaustive}
        if len(sequences)!=1:
            return None
        seq=next(iter(sequences))
        if req.mode=="first":
            result=seq[0]
        elif req.mode=="last":
            result=seq[-1]
        elif req.pivot in seq:
            p=seq.index(req.pivot)+(1 if req.mode=="immediately after" else -1)
            if not 0<=p<len(seq):
                return None
            result=seq[p]
        else:
            return None
        if result not in req.choices:
            return None
        i=req.choices.index(result)
        witnesses={o.witness for o in rows if o.ordered and o.exhaustive}
    return i,tuple(sorted(witnesses))
