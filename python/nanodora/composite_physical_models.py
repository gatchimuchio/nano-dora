# SPDX-License-Identifier: Apache-2.0
"""Typed composition of existing model operations with explicit stage references.

Each stage identifies one previously registered physical scope. Its local
observations are parsed with the same proven prose compiler; an explicitly
named input may be bound to an earlier stage's output. Dimensions and domain
must agree exactly. No choice/implicit unit conversion/invented observations.
"""
import math
import re
from .physical_model_registry import SCALAR_MODELS, EXTENDED_SCALAR_MODELS
from .electromagnetic_material_models import _conductivity_notation
from .physics_model_support import Model,_lookup,admissible,exact_choice,target_request
from .scientific_prose_adapter import _compile,_request
from .extended_physical_support import _scope

_HEAD=re.compile(r"^(?:consider\s+)?(?:(?:an?|the)\s+)?(?:chained|composite|multistage|coupled sequential) physical model\s*[:.]\s*",re.I)
_STAGE=re.compile(r"(?:^|[.;]\s+)(?:stage)\s+([A-Z][A-Z0-9]{0,3})\s*:\s*",re.I)
_ASK=re.compile(r"[.;]\s*(?:find|calculate|determine|compute|what is)\s+(?:the\s+)?(?:stage)\s+([A-Z][A-Z0-9]{0,3})\s+(?:output\s+)?(.+?)\s*[.?]?\s*$",re.I)
_LINK=re.compile(r"^(?:(?:the|its)\s+)?(.+?)\s+(?:is supplied by|is taken from|is equal to|comes from|uses|=)\s+(?:the\s+)?stage\s+([A-Z][A-Z0-9]{0,3})(?:'s|\s+output)\s+(.+)$",re.I)

def _evaluate_stage(text,stages,registry=SCALAR_MODELS):
    possibilities=[]
    for model in registry:
        scope=_scope(model.headers).match(text)
        if scope is None:continue
        body=text[scope.end():].strip(" .;:,")
        # Links are completely separated by semicolons, preserving ordinary
        # role prose and units in the remaining observation clauses.
        bindings={};local=[];failed=False;trace=[];dependencies=set()
        for section in body.split(";"):
            section=section.strip()
            # First link may follow the scope connector "with".
            link=_LINK.fullmatch(re.sub(r"^(?:with|has|having)\s+","",section,flags=re.I))
            if link is None:
                local.append(section);continue
            key=_lookup(link[1].strip(),model.inputs)
            source_id=link[2].upper()
            if key is None or key in bindings or source_id not in stages:failed=True;break
            source_model,source_obs=stages[source_id]
            rolemap={k:r[0] for k,r in source_model.outputs.items()}
            outkey=_lookup(link[3].strip(),rolemap)
            if outkey is None or source_id not in stages:failed=True;break
            if rolemap[outkey].dimensions!=model.inputs[key].dimensions:failed=True;break
            source_formula=source_model.outputs[outkey][1]
            try:
                raw=float(source_model.outputs[outkey][2](dict(source_obs)))
                if not math.isfinite(raw) or not admissible(raw,model.inputs[key].domain):raise ValueError("input domain")
            except (ArithmeticError,ValueError,TypeError,KeyError):failed=True;break
            bindings[key]=raw;dependencies.add(source_id)
            trace.append(f"bound {key} <- stage {source_id} {outkey}: {raw:.17g} {model.inputs[key].si}; {source_formula}")
        if failed:continue
        roles={k:r for k,r in model.inputs.items() if k not in bindings}
        remaining="; ".join(local).strip(" .;,")
        if roles:
            projection=Model(model.name,model.headers,roles,{})
            obs=_compile(remaining,projection)
            if obs is None:continue
        else:
            if remaining:continue
            obs=()
        observed={k:v for k,_,v in obs};observed.update(bindings)
        if set(observed)!=set(model.inputs):continue
        possibilities.append((model,observed,(*[f"observed {k}={raw}" for k,raw,_ in obs],*trace),dependencies))
    return possibilities[0] if len(possibilities)==1 else None

def find_composite_physical_models(question,choices,*,registry=SCALAR_MODELS):
    if not isinstance(question,str) or not 12<=len(question)<=9000:return ()
    q=" ".join(_conductivity_notation(question).split());header=_HEAD.match(q)
    if header is None:return ()
    request=_ASK.search(q)
    if request is None or request.start()<header.end():return ()
    source=q[header.end():request.start()].strip()
    segments=tuple(_STAGE.finditer(source))
    if not 2<=len(segments)<=8 or segments[0].start()!=0:return ()
    stages={};proof=[];edges={}
    for i,m in enumerate(segments):
        ident=m[1].upper()
        if ident in stages:return ()
        body=source[m.end():(segments[i+1].start() if i+1<len(segments) else len(source))].strip()
        evaluated=_evaluate_stage(body,stages,registry)
        if evaluated is None:return ()
        model,obs,trace,deps=evaluated
        stages[ident]=(model,obs);edges[ident]=deps
        proof.extend((f"stage {ident} scope={model.name}",*trace))
    target=request[1].upper()
    if target not in stages:return ()
    reachable={target};front=[target]
    while front:
        for dep in edges[front.pop()]:
            if dep not in reachable:reachable.add(dep);front.append(dep)
    if reachable!=set(stages):return ()
    model,obs=stages[target]
    wanted=_request(request[2],model)
    if wanted is None:return ()
    output=target_request(wanted,{k:v[0] for k,v in model.outputs.items()})
    if output is None:return ()
    outkey,role,display=output
    try:
        _,formula,op=model.outputs[outkey];value=float(op(obs))
        if not math.isfinite(value):return ()
        if any(not isinstance(c,str) for c in choices):return ()
        idx=exact_choice(tuple(_conductivity_notation(c) for c in choices),value,role,display)
    except (ArithmeticError,ValueError,TypeError,KeyError):return ()
    if idx is None:return ()
    # Every stage participates in the typed dependency closure of the output.
    return ((idx,"composite:"+model.name+":"+outkey,value,role.si,(*proof,f"stage {target} {formula}",f"derived {outkey}={value:.17g} {role.si}")),)


def find_composite_scientific_r28(question,choices):
    return find_composite_physical_models(question,choices,registry=EXTENDED_SCALAR_MODELS)
