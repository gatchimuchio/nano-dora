# SPDX-License-Identifier: Apache-2.0
"""Two-sided doubled smaller conditional binomial tail and continuity-corrected McNemar statistic."""
from mmlu_r36q_support import *
def calc(b,c):
    b=integer(b,0,1000);c=integer(c,0,1000);n=b+c
    if not 0<n<=1000:raise ValueError("discordance count")
    p=F(sum(math.comb(n,i) for i in range(min(b,c)+1)),2**n)
    return n,(b-c)**2/F(n),max(0,abs(b-c)-1)**2/F(n),min(1,2*p)
MODELS=(model('paired binary outcomes with exact conditional mcnemar binomial test',{'b':scalar('first discordant direction count'),'c':scalar('second discordant direction count')},'mcnemar_exact_discordant','Two-sided doubled smaller conditional binomial tail and continuity-corrected McNemar statistic.',calc,
(('total discordant pair count', 'number', False), ('uncorrected test statistic', 'number', False), ('zero truncated continuity corrected test statistic', 'number', False), ('exact doubled tail p value', 'rate', False))),)
def infer(question,choices):return infer_models(question,choices,MODELS)
