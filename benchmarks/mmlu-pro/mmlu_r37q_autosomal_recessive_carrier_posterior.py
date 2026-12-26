# SPDX-License-Identifier: Apache-2.0
"""Calculate genotype probabilities then condition carrier status on unaffected phenotype."""
from mmlu_r37q_support import *
def calc(a,b):
    probability(a,b);rr=a*b;wt=(1-a)*(1-b);het=a*(1-b)+b*(1-a);positive(1-rr)
    return rr,het,wt,het/(1-rr)
MODELS=(model('autosomal recessive abstract mendelian two carrier parents with stipulated unaffected child and complete penetrance',{'a':scalar('first parent transmission probability of recessive allele'),'b':scalar('second parent transmission probability of recessive allele')},'autosomal_recessive_carrier_posterior','Calculate genotype probabilities then condition carrier status on unaffected phenotype.',calc,(('affected genotype probability', 'rate', False), ('carrier genotype probability', 'rate', False), ('wild type homozygote genotype probability', 'rate', False), ('carrier probability given unaffected phenotype', 'rate', False))),)
def infer(question,choices):return infer_models(question,choices,MODELS)
