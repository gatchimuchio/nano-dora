# SPDX-License-Identifier: Apache-2.0
"""Projection of complete typed prose records into independent R37 models."""
from mmlu_r31n_projection import infer_models
from mmlu_r37_model_registry import MODEL_GROUPS
from mmlu_r36n_model_compiler import ALL as PREVIOUS
MODELS=tuple(m for group in MODEL_GROUPS for m in group)
ALL=(*PREVIOUS,*MODELS)
def infer(q,choices):return infer_models(q,choices,MODELS)
