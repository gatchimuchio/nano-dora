# SPDX-License-Identifier: Apache-2.0
"""Reuse the established scalar proof and prose grammar for independent readers."""
import re
from functools import lru_cache
from .physics_model_support import solve_models
from .scientific_prose_adapter import _ASK,_PREFIX,_compile,_request,_MAX_CHARS

@lru_cache(maxsize=256)
def _scope(headers):
    return re.compile(r"^"+_PREFIX+r"(?:"+"|".join(
        re.escape(x) for x in sorted(headers,key=len,reverse=True))+r")(?=\s|[.,;:])",re.I)

def solve_extended_models(models,question,choices):
    direct=solve_models(models,question,choices)
    if direct:return direct
    if not isinstance(question,str) or not 8<=len(question)<=_MAX_CHARS:return ()
    text=" ".join(question.split())
    asks=tuple(_ASK.finditer(text))
    if len(asks)!=1:return ()
    given=text[:asks[0].start()].strip().rstrip(" .?!;,")
    request=text[asks[0].end():]
    found=[]
    for model in models:
        m=_scope(model.headers).match(given)
        if m is None:continue
        body=given[m.end():].strip(" .;:,")
        body=re.sub(r"^(?i:occurs|is considered|is given|is specified|is studied)\s*[.;]\s*","",body)
        wanted=_request(request,model)
        if wanted is None:continue
        observations=_compile(body,model)
        if observations is None:continue
        canonical=(model.headers[0]+" with "+"; ".join(
            f"{model.inputs[key].names[0]} = {raw}" for key,raw,value in observations)+". Find "+wanted+".")
        found.append((model,canonical))
    if len(found)!=1:return ()
    model,canonical=found[0]
    return tuple((i,"prose:"+law,value,unit,(f"source={given}",f"canonical={canonical}",*trace))
                 for i,law,value,unit,trace in solve_models((model,),canonical,choices))
