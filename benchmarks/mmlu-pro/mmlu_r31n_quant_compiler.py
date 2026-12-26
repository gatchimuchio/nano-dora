# SPDX-License-Identifier: Apache-2.0
"""Compile multi-sentence model descriptions to independent numerical laws."""
from mmlu_r31n_projection import infer_models
from mmlu_r31_model_registry import MODEL_GROUPS
MODELS=tuple(m for group in MODEL_GROUPS for m in group)
def infer(question,choices):
    return infer_models(question,choices,MODELS)
