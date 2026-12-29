# SPDX-License-Identifier: Apache-2.0
"""Extend proven natural and compositional model routes to new R29 scopes."""
from functools import lru_cache
from .scientific_scalar_models_r29 import MODELS
from .physical_model_registry import EXTENDED_SCALAR_MODELS_R29
from .scientific_question_first_r28 import _find_question_first
from .extended_physical_support import _scope
from .composite_physical_models import find_composite_physical_models

@lru_cache(maxsize=1)
def scopes():
    return tuple((m,_scope(m.headers)) for m in MODELS)

def find_scientific_question_first_r29(question,choices):
    return _find_question_first(question,choices,scopes(),MODELS)

def find_composite_scientific_r29(question,choices):
    return find_composite_physical_models(question,choices,registry=EXTENDED_SCALAR_MODELS_R29)
