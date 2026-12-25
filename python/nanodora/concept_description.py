# SPDX-License-Identifier: Apache-2.0
"""Complete genus, differentiator and component relations in definitions.

This is a language grammar, not a synonym ranker. Each recognized phrase
contributes its entire genus, relation, modality and role value. An unordered
list is normalized only for a grammatical conjunction of peer attributes or
an explicit complete component list. Unknown, conditional or elliptical
descriptions do not contribute a fact.
"""
from __future__ import annotations
import re
import unicodedata

from .semantic_memory import _FORMS, _LEMMAS

_ARTICLE=r"(?:the |a |an )?"
_SCOPE=re.compile(r"\b(?:if|unless|when|while|although|because|before|after|until|"
                  r"suppose|hypothetical|fictional|example|usually|sometimes|typically|"
                  r"may|might|would|could|should|never|only|except|or|nor|rather than|"
                  r"instead of|approximately|possibly|probably|either|neither)\b",re.I)
_UNBOUND=re.compile(r"\b(?:it|its|they|their|he|his|she|her|this|these|those|"
                    r"who|whom|whose|which|that|and|or|not|no|"
                    r"is|are|was|were|has|have|had|will|must|can|"
                    r"some|all|every|each|any|then|therefore|but)\b",re.I)
_HEAD_BLOCK=re.compile(r"\b(?:from|to|by|in|on|of|for|with|at|into|as|a|an|the)$",re.I)
# Linguistic inflections and grammatical nominal roles; no domain facts.
_MORE="belong consist constitute comprise classify distribute represent distinguish describe refer identify recognize characterize organize associate coordinate participate interact adapt vary occupy convert compose combine exchange communicate regulate maintain respond mobilize consume preserve define yield govern quantify calculate evaluate establish indicate constrain account include exclude limit prevent tolerate facilitate enable require need ensure demonstrate determine specify apply serve share".split()
_FORMS_EXT=dict(_FORMS)
for stem in sorted(set(_MORE)|_LEMMAS):
    if not re.fullmatch(r"[a-z]+",stem):continue
    _FORMS_EXT.setdefault(stem,stem)
    singular=(stem[:-1]+"ies" if stem.endswith("y") and len(stem)>1 and stem[-2] not in "aeiou" else
              stem+"es" if stem.endswith(("s","x","z","ch","sh","o")) else stem+"s")
    _FORMS_EXT.setdefault(singular,stem)


def _word(s):
    return " ".join(unicodedata.normalize("NFKC",s).casefold().replace("’","'").strip().strip(".").split())


def _noun(s):
    v=re.sub(r"^(?:the|a|an) ","",_word(s))
    if not (1<=len(v)<=160 and re.fullmatch(r"[\w][\w '()/.-]*",v)):
        return None
    if _SCOPE.search(v) or _UNBOUND.search(v) or _HEAD_BLOCK.search(v):
        return None
    if v.count("(")!=v.count(")") or v.count("(")>1:
        return None
    return v


def _complete_list(raw):
    # Explicitly exhaustive "consists/composed of" constructions, not
    # examples ("including") or open-ended prose. No skipped empty entry.
    if re.search(r"\b(?:such as|etc\.?|including|for instance|among others|and so forth|other)\b|\.\.\.",raw):
        return None
    parts=re.split(r"(?:,\s*(?:and\s+)?|\s+and\s+)",raw)
    if not 1<=len(parts)<=12:
        return None
    # Mixed bare and multiword conjuncts can conceal a shared noun
    # ("red and blue tubes"). Do not construct a complete member list
    # from that surface form without an article boundary.
    if (len(parts)>1 and "," not in raw and
            not all(re.match(r"^(?:the|a|an) ",p) for p in parts) and
            len({len(re.sub(r"^(?:the|a|an) ","",p).split()) for p in parts})!=1):
        return None
    items=tuple(_noun(p) for p in parts)
    if not all(items) or len(set(items))!=len(items):
        return None
    return tuple(sorted(items))


def _genus(raw):
    # Keep class distinction explicit: a taxonomic kind, a physical
    # individual, a set/collection or a group are not synonymous.
    s=re.sub(r"^(?:the|a|an) ","",_word(raw))
    if m:=re.fullmatch(r"(type|kind|category|class|form) of (.+)",s):
        value=_noun(m[2])
        if value:
            return ("taxon" if m[1] in {"type","kind","category","class"} else "form",value)
        return None
    if m:=re.fullmatch(r"(set|group|collection|series|sequence|pair|combination) of (.+)",s):
        values=_complete_list(m[2])
        if values:
            # Sequences and series have an order, so the unordered list
            # grammar may not be used to represent them.
            if m[1] in {"series","sequence"}:
                return None
            return (m[1],*values)
        return None
    n=_noun(s)
    return ("entity",n) if n else None


def _one_condition(text):
    s=_word(text)
    # Only a closed modifier of the described genus is interpreted.
    mode="actual"
    if m:=re.fullmatch(r"(can|must) (.+)",s):
        mode,s=m.groups()
    if m:=re.fullmatch(r"(?:is|are) (?:used|designed|intended) (?:to|for) (.+)",s):
        # Function, design and intention are distinct. Preserve the full
        # action phrase rather than approximating purpose as actual use.
        use=re.search(r"\b(used|designed|intended)\b",s)[1]
        tail=m[1].split(maxsplit=1)
        if len(tail)!=2 or tail[0] not in _FORMS_EXT or not (arg:=_noun(tail[1])):
            return None
        return ("purpose:"+use,mode,_FORMS_EXT[tail[0]],arg)
    if m:=re.fullmatch(r"(?:consists? of|(?:is|are) (?:made up of|composed of)) (.+)",s):
        components=_complete_list(m[1])
        if components:
            return ("composition",mode,*components)
        return None
    if m:=re.fullmatch(r"(?:has|have) (.+)",s):
        attr=_noun(m[1])
        return ("possesses",mode,attr) if attr else None
    if m:=re.fullmatch(r"(?:is|are) (.+)",s):
        p=_noun(m[1])
        return ("state",mode,p) if p else None
    if m:=re.fullmatch(r"([\w-]+) (.+)",s):
        verb=_FORMS_EXT.get(m[1])
        obj=_noun(m[2])
        if verb and obj and verb not in {"be","do","have"}:
            return ("predicate",mode,verb,obj)
    return None


def _restrictions(raw):
    # An explicit repeated relative phrase, or a list of full predicates
    # sharing their grammatical subject. Never list noun objects after a
    # single verb as independent propositions.
    if _SCOPE.search(raw):return None
    cond=_one_condition(raw)
    if cond:
        return (cond,)
    pieces=re.split(r",?\s+and\s+(?:(?:that|which)\s+)?",raw)
    if not 2<=len(pieces)<=6:return None
    values=tuple(_one_condition(x) for x in pieces)
    if not all(values) or len(set(values))!=len(values):return None
    return tuple(sorted(values))


def _pack(genus,restrictions):
    # The delimiters are internal typed role markers, never shared token
    # counts. Endpoints and qualifiers remain present in comparison.
    items=("genus="+":".join(genus),)
    return "concept:genus_differentiator",items+tuple("restriction="+":".join(r) for r in restrictions)


def describe_concept(text):
    s=_word(text)
    if not 1<=len(s)<=350 or _SCOPE.search(s) or re.search(r'[!?;:\n\"“”]',s):
        return None
    # Explicit relative clause. A free "group of X that" is attachment-
    # ambiguous, so collective classes require 'whose members' instead.
    if m:=re.fullmatch(r"(.+?) (?:that|which) (.+)",s):
        g=_genus(m[1]);conditions=_restrictions(m[2])
        if g and conditions and g[0] not in {"set","group","collection","pair","combination"}:
            return _pack(g,conditions)
        return None
    if m:=re.fullmatch(r"(.+?) whose members (.+)",s):
        g=_genus(m[1]);conditions=_restrictions(m[2])
        if g and g[0] in {"set","group","collection"} and conditions:
            return _pack(g,tuple(("member",*r) for r in conditions))
        return None
    # A reduced relative "X consisting of Y" has the same exact
    # composition as "X that consists of Y"; no open 'including' lists.
    if m:=re.fullmatch(r"(.+?) (?:consisting of|composed of|made up of) (.+)",s):
        g=_genus(m[1]);parts=_complete_list(m[2])
        if g and parts:
            return _pack(g,(("composition","actual",*parts),))
        return None
    if m:=re.fullmatch(r"(.+?) with (.+)",s):
        g=_genus(m[1]);attr=_noun(m[2])
        if g and attr and g[0]=="entity" and not re.search(r"\b(?:using|via|by|through)\b",m[2]):
            # Preserve an attribute modifier; do not conflate "with" on
            # a non-entity process with a method or instrument.
            if not re.search(r"\b(?:process|operation|action|reaction|event|method|technique|procedure|movement|transfer|production)\b",g[1]):
                return _pack(g,(("possesses","actual",attr),))
        return None
    # Standalone explicit class or collection descriptions.
    g=_genus(s)
    if g and g[0]!="entity":
        return "concept:genus",tuple("genus="+x for x in g)
    return None

def concept_query(fields):
    words=[]
    for field in fields:
        if field.startswith("genus="):
            pieces=field.removeprefix("genus=").split(":")
            types={"entity","taxon","form"}
            words.extend(x for x in pieces if x not in types)
        elif field.startswith("restriction="):
            pieces=field.removeprefix("restriction=").split(":")
            markers={"member","predicate","actual","state","possesses","purpose","used","designed","intended","composition"}
            words.extend(x for x in pieces if x not in markers)
        else:
            words.append(field)
    return " ".join(words)+" definition"
