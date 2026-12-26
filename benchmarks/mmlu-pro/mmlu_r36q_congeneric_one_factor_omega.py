# SPDX-License-Identifier: Apache-2.0
"""Derive sum-score true/error variance and McDonald omega total from explicitly given loadings and error variances."""
from mmlu_r36q_support import *
def calc(l,e):
    matching(l,e);nonnegative(*e);a=sum(l)**2;b=sum(e);positive(a+b)
    return a,b,a+b,a/(a+b)
MODELS=(model('congeneric one factor measurement model with standardized latent variance one and independent item errors',{'l':vec('item loading vector'),'e':vec('independent error variance vector')},'congeneric_one_factor_omega','Derive sum-score true/error variance and McDonald omega total from explicitly given loadings and error variances.',calc,
(('sum score factor variance', 'number', False), ('sum score residual variance', 'number', False), ('total model implied sum score variance', 'number', False), ('omega total reliability', 'rate', False))),)
def infer(question,choices):return infer_models(question,choices,MODELS)
