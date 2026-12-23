# SPDX-License-Identifier: Apache-2.0
"""Compositional definition descriptions with explicit event/quantity roles.

The inventory is linguistic (verb inflection and nominalization), not
scientific world knowledge. Every argument must be observed in the source
description. Voice, ordered roles, modality, qualifiers and kind of
definition remain part of the resulting relation. No lexical similarity
or candidate name is a truth witness.
"""
import re
import unicodedata

# base, finite, gerund, passive, nominalization
_VERBS=(
    ("absorb","absorbs","absorbing","absorbed","absorption"),
    ("emit","emits","emitting","emitted","emission"),
    ("release","releases","releasing","released","release"),
    ("produce","produces","producing","produced","production"),
    ("form","forms","forming","formed","formation"),
    ("synthesize","synthesizes","synthesizing","synthesized","synthesis"),
    ("transport","transports","transporting","transported","transport"),
    ("transfer","transfers","transferring","transferred","transfer"),
    ("convert","converts","converting","converted","conversion"),
    ("transform","transforms","transforming","transformed","transformation"),
    ("remove","removes","removing","removed","removal"),
    ("add","adds","adding","added","addition"),
    ("separate","separates","separating","separated","separation"),
    ("decompose","decomposes","decomposing","decomposed","decomposition"),
    ("degrade","degrades","degrading","degraded","degradation"),
    ("dissolve","dissolves","dissolving","dissolved","dissolution"),
    ("activate","activates","activating","activated","activation"),
    ("inhibit","inhibits","inhibiting","inhibited","inhibition"),
    ("regulate","regulates","regulating","regulated","regulation"),
    ("bind","binds","binding","bound","binding"),
    ("distribute","distributes","distributing","distributed","distribution"),
    ("incorporate","incorporates","incorporating","incorporated","incorporation"),
    ("detect","detects","detecting","detected","detection"),
    ("measure","measures","measuring","measured","measurement"),
    ("store","stores","storing","stored","storage"),
    ("transmit","transmits","transmitting","transmitted","transmission"),
    ("combine","combines","combining","combined","combination"),
    ("attach","attaches","attaching","attached","attachment"),
    ("detach","detaches","detaching","detached","detachment"),
)
_ACTIVE={form:row[0] for row in _VERBS for form in row[:2]}
_GERUND={row[2]:row[0] for row in _VERBS}
_PASSIVE={row[3]:row[0] for row in _VERBS}
_NOMINAL={row[4]:row[0] for row in _VERBS}
_BASES={row[0] for row in _VERBS}|{"calculate","compare","control","generate","determine","identify","verify"}
_GERUND.update({"calculating":"calculate","comparing":"compare","controlling":"control",
                "generating":"generate","determining":"determine","identifying":"identify","verifying":"verify"})
_ACTIVE.update({k:k for k in _BASES})
_ACTIVE.update({"calculates":"calculate","compares":"compare","controls":"control",
                "generates":"generate","determines":"determine","identifies":"identify","verifies":"verify"})


def _alternatives(values):
    return "|".join(re.escape(v) for v in sorted(values,key=lambda s:(-len(s),s)))


_SCOPE=re.compile(r"\b(?:if|unless|while|when|although|despite|because|before|after|since|until|"
                  r"typically|usually|sometimes|often|may|might|could|would|should|can|must|"
                  r"not|never|except|only|sometimes|possibly|approximately|probably|"
                  r"hypothetical|fictional|example|suppose|imagine|rather than|instead of)\b",re.I)
_UNBOUND=re.compile(r"\b(?:it|its|they|their|he|his|she|her|this|these|those|which|who|"
                    r"that|some|any|all|every|each|and|or|nor|but|then|therefore|"
                    r"is|are|was|were|has|have|had|will|from|to|into|by|with|via|"
                    r"directly|indirectly)\b",re.I)
_ARTICLE=r"(?:the |a |an )?"
_EVENT_HEAD=r"(?:process|mechanism|reaction|phenomenon|event)"
_KINDS={"process":"process","event":"event","mechanism":"mechanism",
        "reaction":"reaction","phenomenon":"phenomenon"}


def _phrase(raw):
    value=" ".join(unicodedata.normalize("NFKC",raw).strip().casefold().split())
    value=re.sub(r"^(?:the|a|an) ","",value)
    if not re.fullmatch(r"[\w][\w '’/-]{0,125}",value) or _SCOPE.search(value) or _UNBOUND.search(value):
        return None
    return value


def _roles(tail):
    # Explicit object followed by directed source/destination/agent roles.
    # Do not drop modifiers or combine repeated/misordered role markers.
    values={}
    pieces=re.split(r"\s+(from|to|into|by|with|via)\s+",tail)
    if not pieces or len(pieces)%2!=1:
        return None
    obj=_phrase(pieces[0])
    if not obj:
        return None
    values["object"]=obj
    aliases={"from":"source","to":"destination","into":"interior","by":"agent","with":"means","via":"via"}
    for marker,raw in zip(pieces[1::2],pieces[2::2]):
        key=aliases[marker]
        phrase=_phrase(raw)
        if not phrase or not re.search(r"[^\W\d_]",phrase) or key in values:
            return None
        values[key]=phrase
    return values


def _event(kind,verb,values):
    return ("event:"+kind+":"+verb,tuple(f"{name}={values[name]}" for name in
            ("agent","object","source","destination","interior","means","via") if name in values))


def _event_description(text,endpoint):
    s=text
    kind="process"
    wrapper=re.fullmatch(_ARTICLE+rf"({_EVENT_HEAD}) (?:in which|by which|where) (.+)",s)
    # Use a leading explicit event wrapper to parse a finite clause.
    if wrapper:
        kind=_KINDS[wrapper[1]]
        tail=wrapper[2]
        # Passive entity-to-entity conversions have the same explicit
        # directional roles as the existing change/transfer grammar.
        if kind=="process":
            if m:=re.fullmatch(r"(.+?) (?:is|are) (?:converted|transformed) (?:into|to) (.+)",tail):
                a,b=endpoint(m[1]),endpoint(m[2])
                if a and b and a!=b:
                    return "change",(a,b)
            if m:=re.fullmatch(r"(.+?) (?:is|are) transferred from (.+?) to (.+)",tail):
                a,b,c=map(endpoint,m.groups())
                if a and b and c and b!=c:
                    return "transfer",(a,b,c)
        if m:=re.fullmatch(r"(.+?) (?:is|are) ("+_alternatives(_PASSIVE)+r")(?: (.+))?",tail):
            obj=_phrase(m[1])
            if not obj:
                return None
            # Reuse the complete role parser by prepending the explicitly
            # observed passive object. A bare trailing phrase is not a role.
            if m[3] and not re.match(r"(?:from|to|into|by|with|via) ",m[3]):
                return None
            values=_roles(obj+(" "+m[3] if m[3] else ""))
            return _event(kind,_PASSIVE[m[2]],values) if values else None
        possible=set()
        for m in re.finditer(r"\s("+_alternatives(_ACTIVE)+r")\s",tail):
            agent=_phrase(tail[:m.start()])
            values=_roles(tail[m.end():])
            if agent and values and "agent" not in values:
                values["agent"]=agent
                possible.add(_event(kind,_ACTIVE[m[1]],values))
        return next(iter(possible)) if len(possible)==1 else None
    # Nominal action with all arguments preserved; e.g. "the production of
    # X by Y" and "the process in which Y produces X" share an event shape.
    if m:=re.fullmatch(_ARTICLE+rf"({_EVENT_HEAD}) of (.+)",s):
        kind=_KINDS[m[1]]
        s=m[2]
    else:
        s=re.sub(r"^(?:the|a|an) ","",s)
    if m:=re.fullmatch(r"("+_alternatives(_NOMINAL)+r") of (.+)",s):
        values=_roles(m[2])
        if values:
            return _event(kind,_NOMINAL[m[1]],values)
    if m:=re.fullmatch(r"("+_alternatives(_GERUND)+r") (.+)",s):
        values=_roles(m[2])
        if values:
            return _event(kind,_GERUND[m[1]],values)
    return None


def _function_description(text):
    heads=r"instrument|device|method|technique|procedure|system|unit"
    # The class is material: a measuring unit is not an instrument and
    # neither is automatically identical to a method or system.
    if m:=re.fullmatch(_ARTICLE+r"("+heads+r") (?:(used|designed) )?to ("+_alternatives(_BASES)+r") (.+)",text):
        values=_roles(m[4])
        if values:
            purpose="design" if m[2]=="designed" else "use"
            return _event("function-"+purpose+"-"+m[1],m[3],values)
    if m:=re.fullmatch(_ARTICLE+r"("+heads+r") for ("+_alternatives(_GERUND)+r") (.+)",text):
        values=_roles(m[3])
        if values:
            return _event("function-use-"+m[1],_GERUND[m[2]],values)
    if m:=re.fullmatch(_ARTICLE+r"("+heads+r") that ("+_alternatives(_ACTIVE)+r") (.+)",text):
        values=_roles(m[3])
        if values:
            return _event("function-action-"+m[1],_ACTIVE[m[2]],values)
    if m:=re.fullmatch(_ARTICLE+r"(ability|capacity|tendency)(?: of (.+?))? to ("+_alternatives(_BASES)+r") (.+)",text):
        values=_roles(m[4])
        if not values or "agent" in values:
            return None
        if m[2]:
            subject=_phrase(m[2])
            if not subject:
                return None
            values["agent"]=subject
        kind=m[1]
        return _event(kind,m[3],values)
    return None


def _quantity_description(text,endpoint):
    # These are explicit mathematical relationship paraphrases, not
    # physical law substitutions or equality of vaguely related concepts.
    prefix=_ARTICLE
    pairs=(
        (r"(?:result|quotient|ratio) (?:obtained )?(?:of|by) dividing (.+?) by (.+)","ratio",False),
        (r"instantaneous rate of change of (.+?) with respect to (.+)","derivative",False),
        (r"derivative of (.+?) with respect to (.+)","derivative",False),
        (r"rate of change of (.+?) with respect to (.+)","rate_of_change",False),
        (r"change in (.+?) divided by (?:the )?change in (.+)","finite_difference_ratio",False),
        (r"absolute difference between (.+?) and (.+)","absolute_difference",True),
    )
    for grammar,kind,commute in pairs:
        if m:=re.fullmatch(prefix+grammar,text):
            a,b=map(endpoint,m.groups())
            if not a or not b:
                return None
            return kind,tuple(sorted((a,b))) if commute else (a,b)
    for grammar,kind in (
        (r"reciprocal of (.+)","reciprocal"),
        (r"one divided by (.+)","reciprocal"),
        (r"square of (.+)","square"),
        (r"(.+?) squared","square"),
        (r"square root of (.+)","square_root"),
    ):
        if m:=re.fullmatch(prefix+grammar,text):
            a=endpoint(m[1])
            return (kind,(a,)) if a else None
    return None


def compositional_description(text,endpoint,quantity_endpoint):
    """Return a typed relation/role tuple, or None for any ambiguous form."""
    if not 1<=len(text)<=350 or _SCOPE.search(text) or re.search(r"[?!;:\n\"“”]",text):
        return None
    return (_quantity_description(text,quantity_endpoint)
            or _function_description(text)
            or _event_description(text,endpoint))
