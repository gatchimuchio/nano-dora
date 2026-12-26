# SPDX-License-Identifier: Apache-2.0
"""Semantic roles in overt English sentence frames (not grammatical position).

Active/passive and double-object alternations preserve participant identity.
Distinct lexical valencies prevent guessing a ditransitive role from word order.
Unsupported adjuncts, coordination, pronouns and ambiguous frames abstain.
"""
from __future__ import annotations
import re
from mmlu_model_support import clean

# Surface inflections and underlying event frames. Stative experiencer verbs
# are deliberately separate from volitional agentive transitive events.
_VERBS={
 ("agent","patient"):(
 "break breaks broke broken",
 "open opens opened opened","close closes closed closed",
 "repair repairs repaired repaired","fix fixes fixed fixed",
 "paint paints painted painted","wash washes washed washed",
 "clean cleans cleaned cleaned",
 "destroy destroys destroyed destroyed","cut cuts cut cut",
 "push pushes pushed pushed","pull pulls pulled pulled",
 "prepare prepares prepared prepared","assemble assembles assembled assembled",
 ),
 ("agent","theme"):(
 "carry carries carried carried","move moves moved moved",
 "lift lifts lifted lifted","deliver delivers delivered delivered",
 "transport transports transported transported","bring brings brought brought",
 ),
 ("agent","theme","recipient"):(
 "give gives gave given","send sends sent sent","hand hands handed handed",
 "offer offers offered offered","award awards awarded awarded",
 "lend lends lent lent","pass passes passed passed","show shows showed shown",
 ),
 ("experiencer","stimulus"):(
 "fear fears feared feared","admire admires admired admired",
 "like likes liked liked","love loves loved loved","hate hates hated hated",
 "notice notices noticed noticed","hear hears heard heard",
 "see sees saw seen","remember remembers remembered remembered",
 "recognize recognizes recognized recognized","recognise recognises recognised recognised",
 ),
 ("stimulus","experiencer"):(
 "frighten frightens frightened frightened","surprise surprises surprised surprised",
 "annoy annoys annoyed annoyed","delight delights delighted delighted",
 "worry worries worried worried","upset upsets upset upset",
 "amaze amazes amazed amazed","bore bores bored bored",
 )
}
ACTIVE={};PARTICIPLE={}
for roles,verbrows in _VERBS.items():
    for row in verbrows:
        base,third,past,pp=row.split()
        for v in (base,third,past):
            if v in ACTIVE and ACTIVE[v]!=roles:raise ValueError("ambiguous valency")
            ACTIVE[v]=roles
        PARTICIPLE[pp]=roles
_A="(?:"+"|".join(sorted(ACTIVE,key=lambda s:(-len(s),s)))+")"
_P="(?:"+"|".join(sorted(PARTICIPLE,key=lambda s:(-len(s),s)))+")"
DET=r"(?:the|a|an|this|that|these|those|my|your|his|her|our|their)"
W=r"[a-z][a-z'-]*"
_FILTER={"and","or","with","using","to","from","at","in","on","by","for","into","through","because","when","which","who","that","as","then","before","after","not","is","are","was","were","be","been","being","he","she","they","it","him","her","them","me","us","you","we","i","there","this","these","those"}
def _np(raw):
    s=clean(raw).strip(" '\"")
    if not re.fullmatch(rf"(?:{DET} )?{W}(?: {W}){{0,4}}",s):raise ValueError("noun phrase")
    s=re.sub(r"^(?:"+DET[3:-1]+r") ","",s)
    if not s or any(w in _FILTER or w in ACTIVE for w in s.split()):raise ValueError("role scope")
    return s

def _roles(sentence):
    s=clean(sentence.strip(" '\"")).rstrip(".")
    if not s or len(s)>500:return {}
    # A final explicit instrument clause is an adjunct with an unambiguous
    # cue ('using'), unlike an unqualified 'with' PP.
    tool=None
    m=re.fullmatch(r"(.+?) (?:using|by means of) (.+)",s)
    if m:
        s=m[1];tool=_np(m[2])
    rows={}
    def put(roles,raws):
        if len(roles)!=len(raws):raise ValueError("arity")
        vals=tuple(_np(x) for x in raws)
        if len(vals)!=len(set(vals)):raise ValueError("coreference not explicit")
        return dict(zip(roles,vals))
    # Passive with agent/experiencer explicitly denoted by by-phrase.
    m=re.fullmatch(rf"(.+?) (?:was|were|is|are|has been|have been) ({_P}) (.+?) by (.+)",s)
    if m and len(PARTICIPLE[m[2]])==3:
        rs=PARTICIPLE[m[2]]
        if m[3].startswith("to "):
            rows=put(rs,(m[4],m[1],m[3][3:]))
        else:
            # Recipient promoted to subject; retained object is theme.
            rows=put(rs,(m[4],m[3],m[1]))
    elif (m:=re.fullmatch(rf"(.+?) (?:was|were|is|are|has been|have been) ({_P}) by (.+)",s)):
        rs=PARTICIPLE[m[2]]
        if len(rs)==2:rows=put(rs,(m[3],m[1]))
    elif (m:=re.fullmatch(rf"(.+?) ({_A}) (.+?) to (.+)",s)) and len(ACTIVE[m[2]])==3:
        rows=put(ACTIVE[m[2]],(m[1],m[3],m[4]))
    elif (m:=re.fullmatch(rf"(.+?) ({_A}) (.+)",s)):
        rs=ACTIVE[m[2]]
        if len(rs)==2:
            rows=put(rs,(m[1],m[3]))
        else:
            # Only infer the double-object boundary when the retained theme
            # explicitly starts with a determiner; no guessing between two
            # adjacent unmarked multiword phrases.
            p=re.fullmatch(rf"(.+?) ({DET} .+)",m[3])
            if p:rows=put(rs,(m[1],p[2],p[1]))
    if rows and tool:
        if tool in rows.values():raise ValueError("ambiguous instrument")
        rows["instrument"]=tool
    return rows

_NAMES={"agent":"agent","patient":"patient","theme":"theme","recipient":"recipient","goal":"recipient","experiencer":"experiencer","stimulus":"stimulus","instrument":"instrument"}
def infer(question,choices):
    try:
        q=clean(question)
        # Require the quoted sentence and a requested thematic role to avoid
        # treating a story premise or its context as the isolated model.
        forms=(
            r"(?:in|consider) (?:the sentence |the utterance )?[\"'](.+?)[\"'][,.;]? (?:who|what|which (?:noun phrase|participant|word|entity)) (?:is|functions as|serves as|has the role of) (?:the )?(?:semantic |thematic )?(agent|patient|theme|recipient|experiencer|stimulus|instrument|goal)(?: role)?",
            r"(?:who|what|which (?:noun phrase|participant|word|entity)) (?:is|functions as|serves as|has the role of) (?:the )?(?:semantic |thematic )?(agent|patient|theme|recipient|experiencer|stimulus|instrument|goal)(?: role)? in (?:the sentence |the utterance )?[\"'](.+?)[\"']",
        )
        m=re.fullmatch(forms[0],q)
        if m:sentence,role=m.groups()
        elif (m:=re.fullmatch(forms[1],q)):role,sentence=m.groups()
        else:return None
        roles=_roles(sentence);target=roles.get(_NAMES[role])
        if not target:return None
        vals=[]
        for c in choices:
            try:vals.append(_np(c))
            except ValueError:vals.append(None)
        hits=[i for i,x in enumerate(vals) if x==target]
        if len(hits)!=1:return None
        trace="lexical valency + participant frame: "+", ".join(k+"="+v for k,v in sorted(roles.items()))
        return hits[0],"event_role_projection",trace,target
    except (ValueError,KeyError,TypeError):return None
