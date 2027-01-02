# SPDX-License-Identifier: Apache-2.0
"""R45 quantified independent-domain registry."""
from mmlu_r45_quantitative_core import catalog,solve
from mmlu_r45_quantitative_economics import ROWS as ECONOMICS
from mmlu_r45_quantitative_statistics import ROWS as STATISTICS
from mmlu_r45_quantitative_discrete import ROWS as DISCRETE

MODELS=catalog(ECONOMICS+STATISTICS+DISCRETE)

def infer(question,choices,*,numeric_only=False):
    return solve(question,choices,MODELS)
