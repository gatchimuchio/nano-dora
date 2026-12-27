# SPDX-License-Identifier: Apache-2.0
"""Alternative deterministic complete-observation projection.

Extract complete fields from quantity-first phrases, bounded possessive/
named-subject clauses and goal-first questions. A selected model must be
explicitly named; no candidate answers participate in choosing a model,
filling fields, consuming conditions, or choosing the requested output.
"""
from dataclasses import dataclass
from functools import lru_cache
import re
from mmlu_r31n_projection import read_field,split_goal,Request,_BLOCK
from mmlu_r36n_numeric_guard import safe_numeric_text
from mmlu_model_support import clean

# Exact semantic boundary: disjunctions, unresolved modality, comparative
# bounds, and contrast conditions are not erased by any rewrite.
_EXTRA_BLOCK=re.compile(r"\b(?:approximately|either|or else|depending on|at the same time as another|respectively unless)\b",re.I)
_QUERY=r"(?:find|calculate|compute|determine|give|evaluate|what (?:is|are|was|were|will be|would be)|how much is|how many are)\s+(?:the\s+)?"
_SEP=re.compile(r"(?:\s*;\s*|\s*,\s+(?:and\s+)?|\.\s+|\s+and\s+)",re.I)

def raw(q):
    return " ".join(q.replace("−","-").replace("–","-").replace("’","'").replace("percent","%").strip().rstrip("?.").split())

@lru_cache(maxsize=4096)
def _prefixes(context):
    # A model is recognized only as a complete prefix with a following
    # observation delimiter, never inferred from the answer set.
    m=rf"(?:{context})"
    lead=r"^(?:(?:consider|suppose we have|assume we have|given|for|in)\s+)?(?:an? |the )?"
    rest=r"(?P<body>.+)$"
    return (
      re.compile(lead+m+r"\s+(?:named|called|denoted)\s+(?P<owner>[A-Za-z][A-Za-z0-9]{0,15})\s*(?:[:,.;]\s*|\s+(?:has|has the following|contains|uses|is specified by|is characterized by|with)\s+)"+rest,re.I),
      re.compile(lead+m+r"(?:\s*[:.;,]\s*|\s+(?:has|contains|uses|with|where|is characterized by|is specified by|is described by|is defined by|has the following)\s+)"+rest,re.I),
    )

@lru_cache(maxsize=4096)
def _context_only(context):
    return re.compile(r"^(?:an? |the )?(?:"+context+r")$",re.I)

@lru_cache(maxsize=10000)
def _reverse_pattern(names):
    # No arbitrary suffix matching: the whole field's label must be present,
    # and the baseline typed reader must consume the entire preceding value.
    return re.compile(r"^(?:(?:a|an|the)\s+)?(?P<value>.+?)"
        r"(?:\s+(?:as|for|is|are|was|were|equals?)\s+(?:the\s+)?|\s+)"
        r"(?P<label>(?:"+names+r"))$",re.I)

def _strip_owner(segment,owner):
    values=[segment]
    if owner:
        # Pronouns and explicit possessives refer only to the declared owner.
        p=rf"^(?:{re.escape(owner)}'s\s+|{re.escape(owner)}\s+(?:has|contains|uses|is given by)\s+)"
        m=re.match(p,segment,re.I)
        if m:values.append(segment[m.end():].strip())
    # Generic single-model references: never strip arbitrary entity names.
    m=re.match(r"^(?:the system's\s+|the model's\s+|the system\s+(?:has|contains|uses)\s+|the model\s+(?:has|contains|uses)\s+|its\s+)",segment,re.I)
    if m:values.append(segment[m.end():].strip())
    return tuple(dict.fromkeys(values))

def _field_values(segment,field,owner):
    found=set()
    for s in _strip_owner(segment,owner):
        prefixes=(s,)
        if s.startswith(("a ","an ","the ")):prefixes+=(s.split(" ",1)[1],)
        for p in dict.fromkeys(prefixes):
            r=read_field(field,p)
            if r is not None and r[1]==len(p):found.add(r[0])
            m=_reverse_pattern(field.names).fullmatch(p)
            if m:
                v=m["value"].strip()
                # Parse in the original field reader after a strictly local
                # order inversion. Unit case, sign and value are unmodified.
                rewrite=m["label"]+" "+v
                if _BLOCK.search(v) or _EXTRA_BLOCK.search(v):continue
                r=read_field(field,rewrite)
                if r is not None and r[1]==len(rewrite):found.add(r[0])
    return found

def _boundaries(s):
    """Return observation boundaries outside vectors, matrices and parentheses."""
    depth=0;levels=[0]*(len(s)+1)
    for i,c in enumerate(s):
        if c in "([{":depth+=1
        elif c in ")]}":depth-=1
        if depth<0:raise ValueError("unbalanced observations")
        levels[i+1]=depth
    if depth:raise ValueError("unbalanced observations")
    hits=[(m.start(),m.end()) for m in _SEP.finditer(s)
          if levels[m.start()]==0 and levels[m.end()]==0]
    if len(hits)>36:raise ValueError("observation clause bound")
    return tuple(hits)+((len(s),len(s)),)

def parse_observations(s,fields,owner=None):
    s=s.strip()
    if not s or len(s)>2400 or _BLOCK.search(s) or _EXTRA_BLOCK.search(s):return None
    boundaries=_boundaries(s);result=[]
    # Bounded exhaustive segmentation preserves field labels containing 'and'
    # or comma, without dropping an unexplained clause or picking one parse.
    visited=0
    def walk(pos,vals):
        nonlocal visited
        visited+=1
        if visited>2500:raise ValueError("projection search bound")
        if pos==len(s):
            if len(vals)==len(fields):result.append(tuple(sorted(vals.items())))
            return
        if len(vals)>=len(fields):return
        for stop,end in boundaries:
            if stop<=pos:continue
            piece=s[pos:stop].strip()
            if not piece:continue
            for name,f in fields.items():
                if name in vals:continue
                for value in _field_values(piece,f,owner):
                    vals[name]=value
                    walk(end,vals)
                    vals.pop(name)
    walk(0,{})
    unique=set(result)
    return unique.pop() if len(unique)==1 else None

def _candidate_views(q,model):
    """Recognize explicit model scope; yield body/goal without modifying facts."""
    sg=split_goal(q)
    if sg:
        data,goal=sg
        for p in _prefixes(model.context):
            m=p.fullmatch(data.strip())
            if m:yield m["body"],goal,m.groupdict().get("owner")
        m=re.fullmatch(r"(?:given|with)\s+(.+),\s+(?:for|in)\s+(.+)",data,re.I)
        if m and _context_only(model.context).fullmatch(m[2]):
            yield m[1],goal,None
    # Explicit purpose before observation record, with complete model name.
    lead=re.fullmatch(r"to\s+(?:find|calculate|compute|determine|evaluate)\s+(?:the\s+)?(.+?)\s+(?:of|for|in)\s+(.+?),\s*(?:use|given|suppose|assume)\s+(.+)",q,re.I)
    if lead and _context_only(model.context).fullmatch(lead[2]):
        yield lead[3],clean(lead[1]),None
    # First ask then complete model context and complete data.
    lead=re.fullmatch(rf"{_QUERY}(.+?)\s+(?:of|for|in)\s+(.+?)\s+(?:when|if|given that)\s+(.+)",q,re.I)
    if lead and _context_only(model.context).fullmatch(lead[2]):
        yield lead[3],clean(lead[1]),None

def project_alternative(q,models):
    if not isinstance(q,str) or len(q)>4000 or not safe_numeric_text(q):return None
    q=raw(q)
    found={}
    for model in models:
        try:
            for body,target,owner in _candidate_views(q,model):
                outputs=[out for key,out in model.outputs.items() if re.fullmatch(key,target,re.I)]
                if len(outputs)!=1:continue
                data=parse_observations(body,model.fields,owner)
                if data is None:continue
                out=outputs[0]
                key=id(model),data,out.law
                found[key]=Request(model.context,body,target,model,data,out)
        except (ValueError,TypeError,ArithmeticError,IndexError,KeyError,re.error):
            continue
        if len(found)>1:return None
    return next(iter(found.values())) if len(found)==1 else None

def infer(q,choices,models):
    if not 2<=len(choices)<=26 or not safe_numeric_text(q,choices):return None
    r=project_alternative(q,models)
    if r is None:return None
    try:
        p=r.output.bind(dict(r.fields),choices)
        if p:return p[0],"r38_alternative_projection_"+p[1],f"complete explicit model and uniquely attributed observations {r.fields}; {p[2]}",p[3]
    except (ValueError,TypeError,ArithmeticError,IndexError,KeyError,re.error):
        return None
    return None
