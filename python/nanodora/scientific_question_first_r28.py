# SPDX-License-Identifier: Apache-2.0
"""Question-first natural prose projection, without candidate-assisted parsing.

All scope words and named observations must be consumed. Scope and target are
resolved before the existing operations are invoked. Multiple parses abstain.
"""
import re
from functools import lru_cache
from .physical_model_registry import EXTENDED_SCALAR_MODELS
from .physics_model_support import solve_models
from .scientific_prose_adapter import _compile, _request
from .extended_physical_support import _scope

_HEAD=re.compile(r'^(?:what\s+(?:is|are)|find|compute|determine|calculate|evaluate)\s+',re.I)
# Relator marks an explicit requested-quantity / model scope relation.
_REL=re.compile(r'\s+(?:for|of|in)\s+',re.I)

@lru_cache(maxsize=1)
def _scopes():return tuple((m,_scope(m.headers)) for m in EXTENDED_SCALAR_MODELS)


def _find_question_first(question,choices,scopes,models):
    if not isinstance(question,str) or not 8<=len(question)<=3200:return ()
    text=' '.join(question.split()).rstrip(' .?')
    head=_HEAD.match(text)
    if head is None:return ()
    body=text[head.end():]
    # Bound search; exact identified model eliminates arbitrary role meaning.
    splits=tuple(_REL.finditer(body))
    if len(splits)>25:return ()
    candidates=set()
    # The first field can follow a colon, comma, one of the explicit
    # relative-role connectors, or a following sentence.
    for split in splits:
        ask=body[:split.start()].strip()
        given=body[split.end():].strip()
        for m,scope in scopes:
            witness=scope.match(given)
            if witness is None:continue
            wanted=_request(ask,m)
            if wanted is None:continue
            state=given[witness.end():].strip(' .;:,')
            obs=_compile(state,m)
            if obs is None:continue
            canonical=m.headers[0]+' with '+'; '.join(m.inputs[k].names[0]+' = '+raw for k,raw,v in obs)+'. Find '+wanted+'.'
            candidates.add((m.name,canonical))
    if len(candidates)!=1:return ()
    name,canonical=next(iter(candidates))
    model=next(m for m in models if m.name==name)
    return tuple((index,'question_first:'+law,value,unit,
                 ('explicit question-first role/scope projection',f'canonical={canonical}',*trace))
                for index,law,value,unit,trace in solve_models((model,),canonical,choices))


def find_scientific_question_first_r28(question,choices):
    return _find_question_first(question,choices,_scopes(),EXTENDED_SCALAR_MODELS)
