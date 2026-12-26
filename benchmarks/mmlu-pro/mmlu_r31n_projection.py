# SPDX-License-Identifier: Apache-2.0
"""Subject-preserving multi-sentence projection to declared exact models.

Every original observation must belong to the same explicit model context.
The goal and typed fields are bound before choices are inspected; unknown
conditions, mismatched units, contradictory/repeated data and ambiguous model
interpretations suspend rather than being erased.
"""
from dataclasses import dataclass
from fractions import Fraction as F
from functools import lru_cache
import mmlu_regex_cache as re
from mmlu_model_support import clean,NUM,SEQ,seq,number
from mmlu_extended_model_support import M,matrix
from mmlu_r31n_units import observed,factor,LOW
from mmlu_r31n_number_words import prefixes
from mmlu_r30q_support import Model,Field
_NUM=rf"(?:{NUM})(?:[eE][+-]?[0-9]{{1,2}})?"
_LINK=r"(?:=|:|is|are|was|were|of|equals?|equal to|stands at|amounts to|amounted to|is given by|are given by)"
_PREFIX=r"(?:(?:and|while|also|additionally)\s+)?(?:(?:it|the model|the system)\s+(?:has|contains|uses|has a|has an|has the)\s+|(?:its|the|an?|given)\s+)?"
_SEP=re.compile(r"\s*(?:;|,(?:\s*and\b)?|\.(?=\s|$)|\band\b|\bwhile\b)\s*",re.I)
_END=r"(?=$|\s*[,;]|\.(?=\s|$)|\s+and\b|\s+while\b)"
_UNIT=r"[A-Za-zµμΩ°%][A-Za-zµμΩ°%0-9^/· -]{0,27}"
_SCALE={"thousand":1000,"million":10**6,"billion":10**9}
_BLOCK=re.compile(r"\b(?:unless|except|rather than|instead of|not given|not known|unknown|might be|could be|at least|at most|more than|less than)\b",re.I)
_QUERY=r"(?:find|calculate|compute|determine|give|evaluate|work out|what (?:is|are|was|were|will be|would be)|how much is|how many are)\s+(?:the\s+)?"
@dataclass(frozen=True)
class Request:
    context:str
    observations:str
    target:str
    model:object
    fields:tuple
    output:object

def _quantity(raw):
    s=raw.replace(",","")
    if re.search(r"[eE]",s):
        a,b=re.split("[eE]",s)
        v=F(a)*F(10)**int(b)
        if abs(v)>10**18 or v.denominator>10**18:raise ValueError("bounded quantity")
        return v
    return number(s)

@lru_cache(maxsize=2048)
def _patterns(names,kind):
    prefix=rf"^{_PREFIX}(?:{names})\s*(?:(?:{_LINK})\s*)?"
    if kind in ("vector","matrix"):
        return (re.compile(prefix+rf"(?P<v>{SEQ if kind=='vector' else M})"+_END,re.I),None)
    # Match the quantity first; unit/scale resolution is separate and exact.
    return re.compile(prefix+rf"(?P<currency>\$\s*|USD\s*)?(?P<v>{_NUM})(?![\w/]|[.,]\d)",re.I), re.compile(rf"^\s*(?P<u>{_UNIT})"+_END)

def read_field(f,raw):
    pat,_=_patterns(f.names,f.kind)
    m=pat.match(raw)
    if f.kind in ("matrix","vector"):
        if not m:return None
        v=matrix(m["v"]) if f.kind=="matrix" else seq(m["v"])
        return v,m.end()
    starts=[]
    if m:
        starts.append((_quantity(m["v"]),m.end(),bool(m["currency"])))
    else:
        pattern=re.compile(rf"^{_PREFIX}(?:{f.names})\s*(?:(?:{_LINK})\s*)?",re.I)
        head=pattern.match(raw)
        if head:
            starts.extend((v,head.end()+end,False) for v,end in prefixes(raw[head.end():]))
    hits=[p for v,end,currency in starts if (p:=_finish(f,raw,v,end,currency)) is not None]
    if not hits:return None
    end=max(k for _,k in hits);vals={v for v,k in hits if k==end}
    return (vals.pop(),end) if len(vals)==1 else None

def _finish(f,raw,v,end,currency):
    # Currency must be explicitly applicable. No USD to other currency guess.
    if currency and f.kind!="cash":return None
    tail=raw[end:]
    sc=re.match(r"\s+(thousand|million|billion)\b",tail,re.I)
    if sc:
        v*=_SCALE[sc[1].lower()];end+=sc.end();tail=raw[end:]
    if abs(v)>10**18:return None
    # Unit aliases are tried in decreasing length and checked at a true
    # observation boundary; exact symbols retain input case.
    candidates=[]
    direct=dict(f.units)
    aliases=sorted(direct,key=len,reverse=True)
    for a in aliases:
        um=re.match(rf"\s*({re.escape(a)})"+_END,tail,re.I)
        if um:
            token=um[1];k=direct[a];seen=observed(token)
            # If unit identity is known, validate conversion to the model basis.
            if seen is not None:
                k=factor(token,f.units)
                if k is None:continue
            elif a.lower() in LOW:continue    # wrong case for known SI token
            candidates.append((v*k,end+um.end()))
    # Try all known exact symbols (including prefixed units omitted by model)
    # and their declared compatible scale. Longest boundary-safe match only.
    if f.units:
        from mmlu_r31n_units import EXACT
        for u in sorted(EXACT,key=len,reverse=True):
            um=re.match(rf"\s*({re.escape(u)})"+_END,tail)
            if um and (k:=factor(um[1],f.units)) is not None:candidates.append((v*k,end+um.end()))
    if candidates:
        longest=max(n for _,n in candidates);vals={x for x,n in candidates if n==longest}
        if len(vals)==1:return vals.pop(),longest
        return None
    if f.required_unit:return None
    if re.match(_END,tail):return v,end
    return None

def parse_fields(text,fields):
    rest=text.strip();found={}
    for _ in range(len(fields)+1):
        if not rest:break
        hits=[]
        for name,f in fields.items():
            item=read_field(f,rest)
            if item is not None:
                value,end=item
                sep=_SEP.match(rest,end)
                if len(rest)==end or sep:hits.append((name,value,sep.end() if sep else end))
        if len(hits)!=1:return None
        name,value,end=hits[0]
        if name in found:return None
        found[name]=value
        rest=rest[end:].strip()
    if rest or set(found)!=set(fields):return None
    return tuple(sorted(found.items()))

def split_goal(raw):
    # A single complete final ask. Decimal punctuation does not open a query.
    p=re.compile(rf"(?:[.;]\s+|,\s+){_QUERY}(.+)$",re.I)
    hits=list(p.finditer(raw))
    if not hits:
        p=re.compile(r"(?:[.;]\s+|,\s+)what would (?:the )?(.+?) be(?:\s+in (.+))?$",re.I)
        hits=list(p.finditer(raw))
        if len(hits)==1:
            h=hits[0];return raw[:h.start()],clean(h[1]+(" in "+h[2] if h[2] else ""))
        return None
    if len(hits)!=1:return None
    h=hits[0];return raw[:h.start()],clean(h[1])
@lru_cache(maxsize=2048)
def _context_pattern(context):
    return re.compile(rf"^(?:(?:consider|suppose we have|assume we have|given|for|in)\s+)?(?:an? |the )?(?:{context})(?:\s*[:.;,]\s*|\s+(?:has|have|with|where|uses|contains|consists of|is characterized by|is defined by|is specified by|is described by)\s+)(.+)$",re.I)
def project(raw,model):
    if not isinstance(model,Model):return None
    s=split_goal(raw)
    if not s:return None
    data,target=s
    # Exact context must be consumed, including its physical or economic
    # applicability conditions. Pronouns can only refer to this single model.
    match=_context_pattern(model.context).fullmatch(data.strip())
    if not match:return None
    text=match[1].strip()
    if _BLOCK.search(text):return None
    outputs=[o for k,o in model.outputs.items() if re.fullmatch(k,target)]
    if len(outputs)!=1:return None
    fs=parse_fields(text,model.fields)
    return Request(data[:match.start(1)].strip(),text,target,model,fs,outputs[0]) if fs is not None else None
def infer_models(question,choices,models):
    if not isinstance(question,str) or len(question)>4000 or not 2<=len(choices)<=26:return None
    q=" ".join(question.replace("−","-").replace("–","-").replace("’","'").replace("percent","%").strip().rstrip("?.").split())
    try:
        records=[r for m in models if (r:=project(q,m)) is not None]
        if len(records)!=1:return None
        r=records[0];p=r.output.bind(dict(r.fields),choices)
        if p is None:return None
        return p[0],"r31_projected_"+p[1],f"one model, complete typed fields {r.fields}; {p[2]}",p[3]
    except (ValueError,ArithmeticError,TypeError,KeyError,IndexError,re.error):return None
