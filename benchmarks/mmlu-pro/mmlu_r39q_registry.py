# SPDX-License-Identifier: Apache-2.0
"""R39 model family: independent complete-record and alternative projections."""
from mmlu_r39q_formal import MODELS as FORMAL
from mmlu_r39q_physical import MODELS as PHYSICAL
from mmlu_r39q_life import MODELS as LIFE
from mmlu_r39q_society import MODELS as SOCIETY
from mmlu_r39q_humanities import MODELS as HUMANITIES
from mmlu_r31n_projection import infer_models
from mmlu_r38n_projection import infer as alternative_infer
from mmlu_r36n_numeric_guard import safe_numeric_text

MODELS=(*FORMAL,*PHYSICAL,*LIFE,*SOCIETY,*HUMANITIES)

def infer(question,choices,*,numeric_only=False):
    if not isinstance(question,str) or not 2<=len(choices)<=26 or not safe_numeric_text(question,choices):
        return None
    proof=infer_models(question,choices,MODELS)
    if proof:
        return proof[0],proof[1].removeprefix("r31_projected_"),proof[2],proof[3]
    return alternative_infer(question,choices,MODELS)
