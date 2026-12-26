# SPDX-License-Identifier: Apache-2.0
"""Project complete multi-sentence records into independent R34 models."""
from mmlu_r31n_projection import infer_models
from mmlu_r34_model_registry import MODEL_GROUPS
from mmlu_r31n_quant_compiler import MODELS as R31
from mmlu_r32n_model_compiler import MODELS as R32
from mmlu_r33n_model_compiler import MODELS as R33
MODELS=tuple(m for group in MODEL_GROUPS for m in group)
ALL=(*R31,*R32,*R33,*MODELS)
def infer(q,choices):return infer_models(q,choices,MODELS)
