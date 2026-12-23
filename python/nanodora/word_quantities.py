# SPDX-License-Identifier: Apache-2.0
"""Finite English decimal number grammar for role-bound quantities.

The grammar converts written cardinal quantities to integers. A quantity is
observed only together with a declared field's complete label. This module
does not infer defaults, bounds, identifiers or units.
"""
import re

_SMALL={word:i for i,word in enumerate(
    "zero one two three four five six seven eight nine ten eleven twelve thirteen fourteen fifteen sixteen seventeen eighteen nineteen".split())}
_TENS={word:10*i for i,word in enumerate(
    "twenty thirty forty fifty sixty seventy eighty ninety".split(),2)}
_ONES="|".join(tuple(_SMALL)[1:10])
_UNDER20="|".join(sorted(_SMALL,key=lambda k:(-len(k),k)))
_DECADES="|".join(_TENS)
_UNDER100=rf"(?:(?:{_DECADES})(?:[- ](?:{_ONES}))?|(?:{_UNDER20}))"
_UNDER1000=rf"(?:(?:{_ONES}) hundred(?: (?:and )?{_UNDER100})?|{_UNDER100})"
NUMBER_WORDS=rf"(?:{_UNDER1000} thousand(?: (?:and )?{_UNDER1000})?|{_UNDER1000})"
_NUM_WORDS=set(_SMALL)|set(_TENS)|{"hundred","thousand","million","billion","trillion","minus","negative","point"}
_NUMBER_RE=re.compile(rf"{NUMBER_WORDS}",re.I)


def _under100(words):
    if len(words)==1:
        return (_SMALL|_TENS).get(words[0])
    if len(words)==2 and words[0] in _TENS and words[1] in _SMALL and 1<=_SMALL[words[1]]<=9:
        return _TENS[words[0]]+_SMALL[words[1]]
    return None


def _under1000(words):
    if "hundred" not in words:
        return _under100(words)
    if len(words)<2 or words[1]!="hundred" or words[0] not in _SMALL or not 1<=_SMALL[words[0]]<=9:
        return None
    rest=words[2:]
    if rest and rest[0]=="and":
        rest=rest[1:]
    b=_under100(rest) if rest else 0
    return None if b is None else _SMALL[words[0]]*100+b


def cardinal(raw):
    if not isinstance(raw,str) or not _NUMBER_RE.fullmatch(raw.strip()):
        return None
    words=raw.lower().replace("-"," ").split()
    if "thousand" not in words:
        return _under1000(words)
    i=words.index("thousand")
    a=_under1000(words[:i])
    tail=words[i+1:]
    if tail and tail[0]=="and":
        tail=tail[1:]
    b=_under1000(tail) if tail else 0
    return None if a is None or a<=0 or b is None else 1000*a+b


def _has_partial_prefix(text,start):
    # Reject suffix-only matches of a larger, unsupported quantity, e.g.
    # "...million three units" and "...minus twenty units".
    previous=re.findall(r"[a-z]+",text[max(0,start-90):start].lower())
    if not previous:
        return False
    return previous[-1] in _NUM_WORDS or (previous[-1]=="and" and len(previous)>1 and previous[-2] in _NUM_WORDS)


def _has_partial_suffix(text,end):
    following=re.match(r"[\s-]+([a-z]+)(?:\s+([a-z]+))?",text[end:],re.I)
    if not following:
        return False
    a,b=(x.casefold() if x else "" for x in following.groups())
    return a in _NUM_WORDS or a=="and" and b in _NUM_WORDS


def role_cardinals(question,labels):
    """Only explicit word-quantity + role or role + assignment relations."""
    results=[]
    for names in labels:
        for label in names:
            pre=rf"(?<![\w-])({NUMBER_WORDS})\s+{label}(?![\w-])"
            for m in re.finditer(pre,question,re.I):
                if not _has_partial_prefix(question,m.start(1)):
                    v=cardinal(m[1])
                    if v is not None:
                        results.append(v)
            post=rf"(?<![\w-]){label}(?![\w-])\s*(?::|=|\bis\b|\bof\b|\bset to\b)\s*({NUMBER_WORDS})(?![\w-])"
            for m in re.finditer(post,question,re.I):
                if not _has_partial_suffix(question,m.end(1)):
                    v=cardinal(m[1])
                    if v is not None:
                        results.append(v)
    return tuple(results)


def declared_count_role(description):
    # A schema-supplied definition such as "number of crates" names the
    # role of a numeric slot. Do not derive aliases from arbitrary words in
    # a description, instructions or example values.
    d=" ".join(str(description).strip().rstrip(".").lower().split())
    m=re.fullmatch(r"(?:the )?(?:number|count|quantity|amount|total number) of ([a-z][a-z -]{1,70})",d)
    if not m:
        return ()
    tail=tuple(re.findall(r"[a-z]+",m[1]))
    if not 1<=len(tail)<=5 or any(x in {"to","of","from","for","with","by","if","when","and","or","not","at","in","on","per","permitted","required","maximum","minimum","example"} for x in tail):
        return ()
    return tail
