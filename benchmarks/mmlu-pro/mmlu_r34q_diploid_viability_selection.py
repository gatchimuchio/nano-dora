# SPDX-License-Identifier: Apache-2.0
"""Weight prior homozygote and heterozygote frequencies by relative viability and normalize to selected cohort."""
from mmlu_r34q_support import *
def calc(p,a,b,c):
    probability(p);nonnegative(a,b,c);q=1-p
    w=(p*p*a,2*p*q*b,q*q*c);m=sum(w);positive(m)
    f=tuple(x/m for x in w);s=f[0]+f[1]/2
    return m,f,s,1-s,s-p
MODELS=(model('single generation ideal biallelic diploid viability selection from hardy weinberg preselection frequencies',{'p':rate('initial first allele frequency'),'a':scalar('first homozygote relative viability'),'b':scalar('heterozygote relative viability'),'c':scalar('second homozygote relative viability')},'diploid_viability_selection','Weight prior homozygote and heterozygote frequencies by relative viability and normalize to selected cohort.',calc,
(('mean relative viability', 'number', False), ('selected genotype frequency vector first homozygote heterozygote second homozygote', 'vector', False), ('selected first allele frequency', 'rate', False), ('selected second allele frequency', 'rate', False), ('first allele frequency change', 'number', False))),)
def infer(question,choices):return infer_models(question,choices,MODELS)
