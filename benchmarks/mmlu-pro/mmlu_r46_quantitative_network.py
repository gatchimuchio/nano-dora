# SPDX-License-Identifier: Apache-2.0
"""Typed named-subject calculation network over independent quantitative laws.

Every stage cites its actual model scope, observations and optional explicit
equalities with other stages. Propagation is unidirectional only when premises
determine a unique value and reversible when the original law proves it.
Choices are matched after the entire connected network has been established.
"""
from fractions import Fraction as F
from functools import lru_cache
from collections import defaultdict,deque
import re
from mmlu_r46_quantitative_catalog import MODELS
from mmlu_r40q_natural import observation_sets,target_roles,bind,unit,_equal
from mmlu_r46_inverse_core import inverse,exact
from mmlu_r37n_numeric_guard import safe_numeric_text
from mmlu_r46_affine_network import discover as affine_discover

NAME=r"[A-Za-z][A-Za-z0-9_]{0,23}"
STAGE=re.compile(r"stage ("+NAME+r") (?:uses|is) (.+)",re.I)
LINK=re.compile(r"(?:the )?(.+?) (?:of|in) stage ("+NAME+r") (?:equals|is equal to|is the same as) (?:the )?(.+?) (?:of|in) stage ("+NAME+r")",re.I)
GOAL=re.compile(r"(?:what (?:is|are)|calculate|find|compute|determine) (?:the )?(.+?) (?:of|in) stage ("+NAME+r")",re.I)
MAX_STAGES=16
MAX_LINKS=48
MAX_CLAUSES=65

@lru_cache(maxsize=1)
def scopes():
    return tuple(sorted(MODELS,key=lambda m:-len(m.scope)))

def stage(text):
    m=STAGE.fullmatch(text)
    if not m:return None
    ident=m[1].casefold();rest=m[2]
    hits=[]
    for model in scopes():
        prefix=re.match(re.escape(model.scope)+r"(?=\s|[:,]|$)",rest,re.I)
        if prefix is None:continue
        body=rest[prefix.end():].strip(" ,:")
        body=re.sub(r"^(?:with|having|has|given)\s+","",body,flags=re.I)
        if not body:
            hits.append((ident,model,()))
        else:
            for obs in observation_sets(body,model.family):
                hits.append((ident,model,obs))
    if len(hits)!=1:return None
    return hits[0]

def field(model,name,*,allow_unit=False):
    roles=target_roles(name,model.family)
    if len(roles)!=1 or not allow_unit and roles[0][1] is not None:raise ValueError("ambiguous field")
    return roles[0]

def factor(a,b):
    if a.unit==b.unit:return F(1)
    if a.unit in ("1","cash","rate") or b.unit in ("1","cash","rate"):raise ValueError("incompatible roles")
    x,y=unit(a.unit),unit(b.unit)
    if x is None or y is None or x[0]!=y[0]:raise ValueError("dimension mismatch")
    return x[1]/y[1]

def _set(values,node,value,role,trace,source):
    if not role.allowed(value):raise ValueError("domain violation")
    if node in values:
        if not _equal(values[node],value):raise ValueError("conflicting observations")
        return False
    values[node]=value;trace.append((node,str(value),source));return True

def derive(models,observations,links,target):
    """Compute exact/approximate forward and exact reversible constraints.

    No arbitrary unresolved constraints are ignored: each participating
    scope must be fully determined and satisfied at the fixed point.
    """
    roles={(n,k):role for n,m in models.items() for k,role in m.family.roles.items()}
    if target not in roles:raise ValueError("unknown target")
    stage_graph=defaultdict(set);edges=[]
    for a,b in links:
        if a==b:raise ValueError("reflexive link")
        if a[0]==b[0]:raise ValueError("explicit inter-scope equality required")
        f=factor(roles[a],roles[b]);edges.append((a,b,f))
        stage_graph[a[0]].add(b[0]);stage_graph[b[0]].add(a[0])
    reached={target[0]};todo=deque(reached)
    while todo:
        n=todo.popleft()
        for v in stage_graph[n]-reached:reached.add(v);todo.append(v)
    if reached!=set(models):raise ValueError("disconnected assumptions")
    values={};trace=[]
    for node,v in sorted(observations.items()):
        _set(values,node,v,roles[node],trace,"observed")
    for _ in range(len(roles)+1):
        changed=False
        for a,b,f in edges:
            if a in values:changed|=_set(values,b,values[a]*f,roles[b],trace,"equality:"+repr(a))
            if b in values:changed|=_set(values,a,values[b]/f,roles[a],trace,"equality:"+repr(b))
        for name,model in sorted(models.items()):
            vals={k:values[name,k] for k in model.inputs if (name,k) in values}
            unknown=tuple(k for k in model.inputs if k not in vals)
            out=(name,"out")
            if not unknown:
                derived=model.value(vals)
                changed|=_set(values,out,derived,roles[out],trace,"forward:"+model.name)
            elif len(unknown)==1 and out in values:
                m=unknown[0]
                # Reversal uses exact inputs only. A non-exact forward result
                # is not silently treated as an exact premise.
                if any(not isinstance(v,(F,int)) for v in (*vals.values(),values[out])):continue
                derived=inverse(model,m,{**vals,"out":values[out]})
                if derived is not None:
                    changed|=_set(values,(name,m),derived,roles[name,m],trace,"inverse:"+model.name)
        if not changed:
            # Simultaneous unknown roles can be determined by an exact
            # elimination across complete stated equalities and authored laws.
            # Cross-multiplied solutions still undergo original validation.
            for node,v in sorted(affine_discover(models,edges,roles,values).items()):
                changed|=_set(values,node,v,roles[node],trace,"simultaneous affine relation")
        if not changed:break
    else:raise ValueError("propagation bound")
    if set(roles)!=set(values):raise ValueError("underconstrained network")
    for name,m in sorted(models.items()):
        if not _equal(m.value({k:values[name,k] for k in m.inputs}),values[name,"out"]):
            raise ValueError("unsatisfied relation")
    if any(not _equal(values[a]*f,values[b]) for a,b,f in edges):
        raise ValueError("unsatisfied equality")
    return values[target],tuple(trace)

def parse(question):
    # The named-stage form is a conservative natural-language contract.
    # Decimal periods are not separators; users may also delimit clauses by
    # line breaks.  A semicolon within observations is preserved.
    text=question.strip().rstrip("?.")
    clauses=[c.strip() for c in re.split(r"\.(?=\s+[A-Za-z])|\n+",text) if c.strip()]
    if not 2<=len(clauses)<=MAX_CLAUSES:return None
    if clauses[0].casefold() in {"consider the linked calculations","consider the following linked calculations","consider this calculation network"}:
        clauses.pop(0)
    goal=GOAL.fullmatch(clauses[-1])
    if goal is None:return None
    models={};observations={};pending=[]
    for clause in clauses[:-1]:
        if STAGE.fullmatch(clause):
            decoded=stage(clause)
            if decoded is None:return None
            n,m,obs=decoded
            if n in models or len(models)>=MAX_STAGES:return None
            models[n]=m
            observations.update({(n,k):v for k,v in obs})
        elif link:=LINK.fullmatch(clause):
            pending.append(link.groups())
            if len(pending)>MAX_LINKS:return None
        else:return None
    if len(models)<2 or not pending:return None
    edges=[]
    for f,a,g,b in pending:
        a,b=a.casefold(),b.casefold()
        if a not in models or b not in models:return None
        k,_=field(models[a],f);l,_=field(models[b],g)
        edge=((a,k),(b,l))
        if edge in edges or edge[::-1] in edges:return None
        edges.append(edge)
    n=goal[2].casefold()
    if n not in models:return None
    k,requested=field(models[n],goal[1],allow_unit=True)
    return models,observations,edges,(n,k),requested

def infer(question,choices,*,numeric_only=False):
    if not isinstance(question,str) or len(question)>12000 or not isinstance(choices,(list,tuple)) or not 2<=len(choices)<=26:
        return None
    if not re.match(r"^(?:stage\s+|consider (?:the(?: following)? linked calculations|this calculation network)\b)",question.strip(),re.I):return None
    if not safe_numeric_text(question,choices):return None
    try:
        decoded=parse(question)
        if decoded is None:return None
        models,observations,links,target,requested=decoded
        value,trace=derive(models,observations,links,target)
        model=models[target[0]]
        i=bind(value,model.family.roles[target[1]],requested,choices,model.approx)
        if i is None:return None
        return i,"r46_quantitative_network","target="+repr(target)+"; witness="+repr(trace),str(value)
    except (ArithmeticError,ValueError,TypeError,IndexError,KeyError,RecursionError,re.error):
        return None
