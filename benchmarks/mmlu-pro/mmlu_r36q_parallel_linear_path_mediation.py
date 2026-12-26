# SPDX-License-Identifier: Apache-2.0
"""Sum coefficient products along supplied disjoint mediator paths and add explicit direct effect."""
from mmlu_r36q_support import *
def calc(a,b,c):
    matching(a,b);v=tuple(x*y for x,y in zip(a,b));d=sum(v)
    if c+d==0:raise ValueError("undefined total effect fraction")
    return v,d,c+d,d/(c+d)
MODELS=(model('hypothetical linear path model with parallel mediators no interaction and given structurally interpreted coefficients',{'a':vec('exposure to mediator path vector'),'b':vec('mediator to outcome path vector'),'c':scalar('direct exposure to outcome path coefficient')},'parallel_linear_path_mediation','Sum coefficient products along supplied disjoint mediator paths and add explicit direct effect.',calc,
(('individual indirect path effect vector', 'vector', False), ('total indirect path effect', 'number', False), ('total structural path effect', 'number', False), ('indirect fraction of nonzero total effect', 'number', False))),)
def infer(question,choices):return infer_models(question,choices,MODELS)
