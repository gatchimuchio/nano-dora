# SPDX-License-Identifier: Apache-2.0
"""R40 natural quantitative closure, independent of answer choices."""
from mmlu_r40q_natural import infer as infer_network
from mmlu_r40q_physics import FAMILIES as PHYSICS
from mmlu_r40q_general import FAMILIES as GENERAL
FAMILIES=(*PHYSICS,*GENERAL)
def infer(question,choices,*,numeric_only=False):
    return infer_network(question,choices,FAMILIES)
