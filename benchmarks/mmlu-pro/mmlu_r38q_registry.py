# SPDX-License-Identifier: Apache-2.0
"""R38 new independent quantitative model and alternative projection registry."""
from mmlu_r38q_math import MODELS as MATH_MODELS
from mmlu_r38q_physical import MODELS as PHYSICAL_MODELS
from mmlu_r38q_life import MODELS as LIFE_MODELS
from mmlu_r38q_society import MODELS as SOCIETY_MODELS
from mmlu_r37n_model_compiler import ALL as PRIOR
from mmlu_r38n_projection import infer as alternative_infer
from mmlu_r36n_numeric_guard import safe_numeric_text
from mmlu_r31n_projection import infer_models as prior_projection
MODELS=(*MATH_MODELS,*PHYSICAL_MODELS,*LIFE_MODELS,*SOCIETY_MODELS)
ALL=(*PRIOR,*MODELS)
def infer(question,choices,*,numeric_only=False):
    if not isinstance(question,str) or not 2<=len(choices)<=26 or not safe_numeric_text(question,choices):
        return None
    # New canonical models are preferred only after prior registries decline.
    a=prior_projection(question,choices,MODELS)
    if a:
        # The proof's actual independent model law follows the compiler prefix.
        return a[0],a[1].removeprefix("r31_projected_"),a[2],a[3]
    return alternative_infer(question,choices,ALL)
