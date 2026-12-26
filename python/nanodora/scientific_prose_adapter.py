# SPDX-License-Identifier: Apache-2.0
"""Strict natural-prose bridge to explicit, existing physical Model readers.

The scope phrase, every observation and requested output must have witnesses
in the question; all remaining text is consumed by a finite grammar. No
candidate is consulted while compiling the observations or choosing a model.
Unsupported modifiers, extra dimensions, ambiguous parse paths and duplicates
abstain. Canonical verification reuses the original model operation.
"""
from functools import lru_cache
import re

from .physics_model_support import (
    admissible, physical_quantity, solve_models, target_request,
)
from .quantity_laws import _QTY
from .electromagnetic_models import _MODELS as _EM
from .optical_astro_models import _MODELS as _OPT
from .quantum_dynamics_models import _MODELS as _QD
from .continuum_transport_models import _MODELS as _CONT
from .thermodynamic_process_models import _MODELS as _THERMO
from .quantum_statistical_models import _MODELS as _QS
from .advanced_wave_plasma_models import _MODELS as _WAVE

_MODELS=(*_EM,*_OPT,*_QD,*_CONT,*_THERMO,*_QS,*_WAVE)
_MAX_CHARS=2800
_MAX_CUTS=45
_MAX_STATES=1200

def _lex(name):
    # Preserve one-letter symbols' case, including distinction M/m or V/v.
    escaped=re.escape(name)
    return escaped if len(name)==1 else "(?i:"+escaped+")"

def _alias_expr(role):
    names=sorted(set(role.names),key=lambda x:(-len(x),x))
    full="(?:"+"|".join(map(_lex,names))+")"
    # A spelled label may be followed by its explicitly corresponding symbol.
    symbols=[_lex(n) for n in names if len(n)<=8 and not re.search(r"\s",n)]
    if symbols:
        spelled=[_lex(n) for n in names if len(n)>1]
        if spelled:
            full="(?:"+"(?:"+"|".join(spelled)+r")\s*\((?:"+"|".join(symbols)+r")\)|"+full+")"
    return full

# These are structural, not scientific, aliases, and do not remove negations.
_LEADING=re.compile(
    r"^(?:(?:it|this (?:system|model|device|process|object)|the system|the model|the process|the object)\s+"
    r"(?:has|have|contains|is specified by|is described by|is characterized by|is given by)\s+"
    r"|(?:with|having|whose|where|has|have|given|at|and|while)\s+"
    r"|(?:the|its|a|an)\s+)",re.I)
_CUT=re.compile(r"\s*[;,]\s*|\.\s+|\s+(?:and|while|with)\s+",re.I)
_ASK=re.compile(r"\b(?:what\s+(?:is|are|will|would)|how\s+(?:much|large|many)(?:\s+(?:is|are))?|"
                r"what(?=\s+\w)|find|calculate|determine|compute|evaluate)\s+",re.I)
_PREFIX=r"(?:(?:consider|given|for|in|take|assume|there is|we have|suppose there is|suppose we have)\s+)?(?:(?:an?|the)\s+)?"

@lru_cache(maxsize=1)
def _scoped():
    return tuple((model,re.compile(r"^"+_PREFIX+
             r"(?:"+"|".join(re.escape(x) for x in sorted(model.headers,key=len,reverse=True))+
             r")(?=\s|[.,;:])",re.I)) for model in _MODELS)

def _strip_leading(text):
    text=text.strip()
    while (m:=_LEADING.match(text)) is not None:
        text=text[m.end():]
    return text.strip()

def _unit_notation(raw):
    # Unambiguous grouped denominator and explicit numerator products.
    # Do not transform an unparenthesized multiplication after a slash.
    m=_QTY.fullmatch(raw)
    if m is None or not m["unit"]:return None
    atom=r"[A-Za-zµμΩ°Å]+(?:\^?[+-]?\d{1,2})?"
    product=rf"{atom}(?:[ *·]+{atom})*"
    grouped=re.fullmatch(rf"({product})\s*/\s*\(({product})\)",m["unit"])
    if grouped:
        top=" ".join(re.split(r"[ *·]+",grouped[1]))
        bottom="/".join(re.split(r"[ *·]+",grouped[2]))
        return m["number"]+" "+top+"/"+bottom
    fraction=re.fullmatch(rf"({product})\s*/\s*({atom})",m["unit"])
    if fraction and re.search(r"[*·]",fraction[1]):
        return m["number"]+" "+" ".join(re.split(r"[ *·]+",fraction[1]))+"/"+fraction[2]
    return None

def _read(raw,role):
    raw=raw.strip()
    try:
        v=physical_quantity(raw,role.dimensions)
        if v is None and (normalized:=_unit_notation(raw)) is not None:
            raw=normalized
            v=physical_quantity(raw,role.dimensions)
        return (raw,v[0]) if v is not None and admissible(v[0],role.domain) else None
    except (ArithmeticError,ValueError,TypeError):
        return None

def _named_single(text,model):
    candidates=set()
    for key,role in model.inputs.items():
        alias=_alias_expr(role)
        # Connector forms are anchored to known model labels. A quantity is
        # dimensionally verified before a parse path exists.
        expressions=(
            r"^"+alias+r"(?:\s*(?:=|:)\s*|\s+(?:(?i:is given as|is set to|is held at|is maintained at|has a value of|takes the value|is|are|was|were|equals?|measures?|of)\s+)?)(.+)$",
            r"^(.+?)\s+(?:(?i:of|for|in|as)\s+)?"+alias+r"$",
        )
        for expr in expressions:
            m=re.fullmatch(expr,text)
            if m and (obs:=_read(m[1],role)):
                candidates.add((key,obs[0],obs[1]))
    return [((k,q,v),) for k,q,v in candidates]

def _pairs(model):
    # Only explicitly temporal endpoints sharing the same named variable
    # may be derived from ordered "from ... to ..." wording.
    starts={}; ends={}
    for key,role in model.inputs.items():
        for name in role.names:
            m=re.fullmatch(r"(initial|final) (.+)",name,re.I)
            if m:
                (starts if m[1].casefold()=="initial" else ends).setdefault(m[2].casefold(),set()).add(key)
    return ((label,next(iter(starts[label])),next(iter(ends[label]))) for label in starts.keys()&ends.keys()
            if len(starts[label])==len(ends[label])==1
            and next(iter(starts[label]))!=next(iter(ends[label])))

def _share_unit(q1,q2):
    m1,m2=_QTY.fullmatch(q1.strip()),_QTY.fullmatch(q2.strip())
    if m1 and m2 and not m1["unit"] and m2["unit"]:
        return q1.strip()+" "+m2["unit"],q2.strip()
    return q1.strip(),q2.strip()

def _paired(text,model):
    found=set()
    for label,k1,k2 in _pairs(model):
        r1,r2=model.inputs[k1],model.inputs[k2]
        if r1.dimensions!=r2.dimensions:
            continue
        b=re.escape(label)
        expressions=(
            (rf"(?i:{b})\s+(?P<verb>(?i:changes?|varies|goes|increases?|decreases?|rises?|falls?))\s+(?i:from)\s+(?P<q1>.+?)\s+(?i:to)\s+(?P<q2>.+)",True),
            (rf"(?i:{b})\s+(?i:is|was)\s+(?P<q1>.+?)\s+(?i:initially)\s+(?i:and)\s+(?P<q2>.+?)\s+(?i:finally)",False),
            (rf"(?i:initial and final {b}s?)\s+(?i:are|were)\s+(?P<q1>.+?)\s+(?i:and)\s+(?P<q2>.+?)\s*,?\s*(?i:respectively)",False),
        )
        for expr,has_verb in expressions:
            m=re.fullmatch(expr,text)
            if m is None:continue
            q1,q2=_share_unit(m["q1"],m["q2"])
            v1,v2=_read(q1,r1),_read(q2,r2)
            if not v1 or not v2:continue
            if has_verb:
                verb=m["verb"].casefold()
                if verb.startswith(("increas","rise")) and v2[1]<=v1[1]:continue
                if verb.startswith(("decreas","fall")) and v2[1]>=v1[1]:continue
            found.add(((k1,v1[0],v1[1]),(k2,v2[0],v2[1])))
    return list(found)

def _constrained_verb(text,model):
    """Small typed elisions: duration, hold temperature, or amount of gas.
    The model must have exactly one applicable named role, not merely a unit.
    """
    results=set()
    text=re.sub(r"^(?i:it|this (?:system|model|process)|the (?:system|model|process))\s+","",text)
    rules=(
        (r"(?i:for|lasting(?: for)?|lasts(?: for)?|over)\s+(.+)",{"duration","elapsed time","interaction time","time"}),
        (r"(?i:operates at|is held at|is maintained at|is at)\s+(.+)",{"temperature","constant temperature","absolute temperature"}),
        (r"(?i:contains|consists of)\s+(.+?)\s+(?i:of gas)",{"amount of gas"}),
    )
    for pattern,labels in rules:
        m=re.fullmatch(pattern,text)
        if not m:continue
        roles=[(k,r) for k,r in model.inputs.items() if labels.intersection(x.casefold() for x in r.names)]
        if len(roles)==1:
            key,role=roles[0]
            if (obs:=_read(m[1],role)):results.add(((key,obs[0],obs[1]),))
    return list(results)

def _segment(raw,model):
    text=_strip_leading(raw)
    possible=_named_single(text,model)+_paired(text,model)+_constrained_verb(text,model)
    # Preserve symbols such as A/a and full verbs: an article-like token can
    # itself be a legitimate model variable.
    if raw.strip()!=text:
        possible+=_named_single(raw.strip(),model)+_paired(raw.strip(),model)+_constrained_verb(raw.strip(),model)
    return tuple(set(possible))

def _compile(body,model):
    # Retain delimiter positions: "initial and final X are ... and ..."
    # is a single paired observation, despite internal conjunctions.
    cuts=[(0,0)]+[(m.start(),m.end()) for m in _CUT.finditer(body)]+[(len(body),len(body))]
    if len(cuts)>_MAX_CUTS:return None
    target=frozenset(model.inputs)
    states=0

    @lru_cache(maxsize=None)
    def segments(i,j):
        return _segment(body[cuts[i][1]:cuts[j][0]],model)

    @lru_cache(maxsize=None)
    def scan(i,used):
        nonlocal states
        states+=1
        if states>_MAX_STATES:raise ValueError("parse search limit")
        if i==len(cuts)-1:
            return ((),) if used==target else ()
        results=set()
        # A field cannot contain arbitrarily many delimiters; six covers
        # paired observations with a comma plus conjunction modifiers.
        for j in range(i+1,min(i+7,len(cuts))):
            for obs in segments(i,j):
                keys=frozenset(k for k,_,_ in obs)
                if len(keys)!=len(obs) or keys&used:continue
                for remainder in scan(j,used|keys):
                    # sort by role key so equivalent parse partitioning is
                    # not treated as semantic ambiguity.
                    results.add(tuple(sorted((*obs,*remainder))))
                    if len(results)>1:return tuple(results)
        return tuple(results)
    try:
        paths=scan(0,frozenset())
    except (ArithmeticError,ValueError,RecursionError):
        return None
    return paths[0] if len(paths)==1 else None

def _request(text,model):
    roles={k:v[0] for k,v in model.outputs.items()}
    s=text.strip().rstrip(" .?!")
    # Exact output-label identification after syntax-only question scaffolding.
    # Never strip "magnitude": that would substitute a signed result.
    s=re.sub(r"^(?:(?:the|its|a|an)\s+|value of\s+)*","",s,flags=re.I)
    s=re.sub(r"\s+(?:will|would)\s+(?:it\s+)?be$","",s,flags=re.I)
    s=re.sub(r"\s+be$","",s,flags=re.I)
    s=re.sub(r",?\s+(?:expressed|measured|reported)\s+in\s+"," in ",s,flags=re.I)
    s=re.sub(r"\s*\(in ([^)]+)\)$",r" in \1",s,flags=re.I)
    variants={s}
    # Inverted auxiliary only when the remaining words exactly match role.
    variants.add(re.sub(r"\s+(?:is|are)\s+"," ",s,count=1,flags=re.I))
    variants.update(re.sub(r"\bthe\s+","",x,flags=re.I) for x in tuple(variants))
    hits={}
    for variant in variants:
        wanted=target_request(variant,roles)
        if wanted is not None:
            key,role,display=wanted
            suffix=" in "+variant.partition(" in ")[2] if display is not None else ""
            hits[(key,display)]=role.names[0]+suffix
    return next(iter(hits.values())) if len(hits)==1 else None

def find_scientific_prose_adapter(question,choices):
    if not isinstance(question,str) or not 8<=len(question)<=_MAX_CHARS:return ()
    text=re.sub(r"\s+"," ",question).strip()
    ask=tuple(_ASK.finditer(text))
    if len(ask)!=1:return ()
    prefix=text[:ask[0].start()].strip().rstrip(" .?!;,")
    request=text[ask[0].end():]
    matched=[]
    for model,scope in _scoped():
        m=scope.match(prefix)
        if m is None:continue
        body=prefix[m.end():].strip(" .;:,")
        body=re.sub(r"^(?i:occurs|is considered|is given|is specified|is studied)\s*[.;]\s*","",body)
        if not body:continue
        # Scope is exactly explicit. No adjective or hidden condition may be
        # dropped between the header and observed field.
        wanted=_request(request,model)
        if wanted is None:continue
        observed=_compile(body,model)
        if observed is None:continue
        canonical=(f"{model.headers[0]} with "+
            "; ".join(f"{model.inputs[key].names[0]} = {raw}" for key,raw,value in observed)+
            ". Find "+wanted+".")
        matched.append((model,canonical))
    # Model selection itself must be choice-independent and unambiguous.
    if len(matched)!=1:return ()
    model,canonical=matched[0]
    result=solve_models((model,),canonical,choices)
    return tuple((index,"prose_adapter:"+law,value,unit,
                  ("explicit prose scope and complete observations",f"canonical={canonical}",*trace))
                 for index,law,value,unit,trace in result)
