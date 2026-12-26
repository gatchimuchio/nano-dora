# SPDX-License-Identifier: Apache-2.0
"""Compile complete multi-sentence records into independently declared R32 laws."""
from mmlu_r31n_projection import infer_models
from mmlu_r32_model_registry import MODEL_GROUPS
MODELS=tuple(m for group in MODEL_GROUPS for m in group)
def infer(question,choices):
    return infer_models(question,choices,MODELS)
