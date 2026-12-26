# SPDX-License-Identifier: Apache-2.0
"""Project complete multi-sentence records into independent R35 models."""
from mmlu_r31n_projection import infer_models
from mmlu_r35_model_registry import MODEL_GROUPS
from mmlu_r34n_model_compiler import ALL as PREVIOUS
MODELS=tuple(m for group in MODEL_GROUPS for m in group)
ALL=(*PREVIOUS,*MODELS)
def infer(q,choices):return infer_models(q,choices,MODELS)
