# SPDX-License-Identifier: Apache-2.0
"""Rank nonzero absolute paired differences; retain signs and tied midranks."""
from mmlu_r34q_support import *
def calc(a,b):
    matching(a,b);d=[x-y for x,y in zip(a,b) if x!=y]
    if not d:raise ValueError("no nonzero differences")
    r=ranks([abs(x) for x in d]);p=sum(z for z,x in zip(r,d) if x>0);n=sum(z for z,x in zip(r,d) if x<0)
    return len(d),p,n,min(p,n),p-n
MODELS=(model('paired two sided wilcoxon signed rank analysis omitting zero differences and using midranks',{'a':vec('first observations'),'b':vec('paired second observations')},'wilcoxon_signed_rank','Rank nonzero absolute paired differences; retain signs and tied midranks.',calc,
(('nonzero pair count', 'number', False), ('positive rank sum', 'number', False), ('negative rank sum', 'number', False), ('two sided minimum rank sum', 'number', False), ('signed rank sum difference', 'number', False))),)
def infer(question,choices):return infer_models(question,choices,MODELS)
